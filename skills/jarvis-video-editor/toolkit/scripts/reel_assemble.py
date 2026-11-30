#!/usr/bin/env python3
"""Stage 4 executor — composite graphics and captions over the base, mix the audio, mux a draft.

Usage: python3 scripts/reel_assemble.py <job>

Picture: one video-only pass (base + graphic clips + the caption strip). Audio is mixed in a
separate process and muxed with the video stream copied — never audio through a heavy video
filter graph (CLAUDE.md non-negotiable).

Audio: speech normalised to the style's target, each sfx cue placed at its timestamp, optional
music bed, then one limiter on the bus. Sound effects come from two places: every graphic gets
the style's sound for its kind on its entrance (override with "sfx": "<name>" or "sfx": false on
the graphic), plus anything in edit.json's own sfx list [{at, name, db?}]. The resolved plan is
written to graphics-build/audio-plan.json so a re-render re-applies the same placements.

Writes outputs/draft_NN.mp4 (next free number) and prints its path.
"""
import json
import re
import sys
from pathlib import Path

from reel_common import ROOT, duration, job_dir, line_beats, load_edit, must_exist, run, video_codec


DENOISE = Path.home() / ".local/share/tib-denoise/bin/deepFilter"


def clean_voice(speech, aud, outd):
    """Background noise out, voice evened up. DeepFilterNet (local, ~1% of real time) — ffmpeg's own
    denoisers either left the room hum in or chewed the words on a noisy hotel-room take (Blake,
    2026-10-21: 'sound is terrible, remove background noise and make me louder'). Then a light
    clean-up chain: rumble cut, a little presence, gentle compression so quiet words come up."""
    v = aud.get("voice")
    if not v:
        return speech
    src = speech
    if v.get("denoise") and DENOISE.exists():
        # atten_lim caps how far a frame can be pulled down: at 30 dB it chewed quiet and trailing
        # words (Blake on IMG_1407 v3: 'cuts out a bit… like a voice changer'); 12 dB keeps them.
        src = outd / "speech-dn.wav"
        run([str(DENOISE.parent / "python"), "-I", str(ROOT / "scripts" / "denoise_voice.py"), str(speech), str(src),
             str(v.get("atten_lim_db", 12))])
        must_exist(src)
    elif v.get("denoise") and (ROOT / "assets" / "models" / "sh.rnnn").exists():
        # No DeepFilterNet (Base44, a fresh machine): ffmpeg's RNN denoiser, mixed 70/30 with the dry voice
        # so it can't chew quiet words. Weaker than DeepFilterNet on a loud room; say so in the report.
        src = outd / "speech-dn.wav"
        model = str(ROOT / "assets" / "models" / "sh.rnnn").replace(":", "\\:")
        run(["ffmpeg", "-v", "error", "-y", "-i", str(speech), "-af", f"arnndn=m='{model}':mix=0.7", str(src)])
        must_exist(src)
        print("  note: DeepFilterNet missing, used ffmpeg's lighter denoiser (arnndn)")
    elif v.get("denoise"):
        print("  WARNING: no denoiser available, voice not denoised")
    out = outd / "speech-clean.wav"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", v["chain"], "-ar", "48000", str(out)])
    return must_exist(out)


def measure(path):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0))


def pick_sfx(aud, role, default, history):
    """One sample per role per cue: rotate through the style's pool so no sample plays twice in a row
    (and the last two for that role are avoided when the pool allows). Falls back to the fixed name."""
    pool = aud.get("sfx_pools", {}).get(role)
    if not pool:
        return default
    recent = history.setdefault(role, [])
    choices = [n for n in pool if n not in recent[-2:]] or [n for n in pool if n != (recent[-1] if recent else None)] or pool
    name = choices[len(recent) % len(choices)]
    recent.append(name)
    return name


def transitions(edit, style):
    """[(time, kind)] from the preset: a whip on the hook to body cut, a shake where each new beat starts."""
    want = style.get("motion", {}).get("transitions") or {}
    if not want or not edit.get("cuts"):
        return []
    out, t, first_beat = [], 0.0, None
    for c in edit["cuts"]:
        beat = c.get("beat", re.sub(r"[a-z]$", "", c["id"]))
        if first_beat is None:
            first_beat = beat
        elif t > 0.5:
            if beat != first_beat and not any(k == "whip" for _, k in out) and want.get("hook"):
                out.append((round(t, 3), want["hook"]))
            elif want.get("beats") and re.search(r"a$", c["id"]) and (not out or t - out[-1][0] > 2.0):
                out.append((round(t, 3), want["beats"]))
        t += c["out"] - c["in"]
    return out


def size_cap(cap, total):
    """Peak bitrate so the finished draft lands under cap["target_mb"] (default 22 MB, Base44 chat takes
    ~25 MB), whatever its length, and never above cap["max"]."""
    if not cap:
        return None
    budget = cap.get("target_mb", 22) * 8e6 / max(total, 1) - 200e3  # leave room for the audio track
    kbps = int(min(float(cap["max"].rstrip("M")) * 1000, budget / 1000))
    return dict(cap, max=f"{max(kbps, 1500)}k", bufsize=f"{max(kbps, 1500) * 2}k")


def sfx_plan(job, edit, style, total):
    aud, cues, hist = style["audio"], [], {}
    if aud.get("sfx") == "off":  # calm preset: no sound design, hand-placed cues only
        edit = dict(edit, graphics=[dict(g, sfx=False) for g in edit.get("graphics", [])])
        aud = dict(aud, sfx_for_punch=None)
    for g in edit.get("graphics", []):
        name = g.get("sfx", aud["sfx_for_kind"].get(g["kind"]))
        if name and g.get("sfx") is None:
            name = pick_sfx(aud, g["kind"], name, hist)
        if name:
            cues.append({"at": g["at"], "name": name, "why": f"graphic {g['id']} in"})
        for t, kind in line_beats(g):  # pen ticks and strikes on a notebook card
            if aud.get("sfx_for_beat", {}).get(kind):
                cues.append({"at": g["at"] + t, "name": pick_sfx(aud, "beat_" + kind, aud["sfx_for_beat"][kind], hist), "why": f"{g['id']}: {kind}"})
        for b in g.get("beats", []):  # moments inside a graphic that land on a spoken word
            if b.get("sfx"):
                cues.append({"at": g["at"] + b["t"], "name": b["sfx"], "db": b.get("db"), "why": f"{g['id']}: {b.get('why', 'beat')}"})
    tlf = job / "transcript" / "timeline.json"  # punch-ins get the style's camera sound
    if aud.get("sfx_for_punch") and tlf.exists():
        for c in json.loads(tlf.read_text())["cuts"]:
            covered = [(g["at"], g["at"] + g["dur"]) for g in edit.get("graphics", []) if g["kind"] in style["graphics"].get("takeovers", [])]
            for at in c.get("pushes", []):
                if any(a0 <= at < b0 for a0, b0 in covered):  # a push hidden under a card makes no sound
                    continue
                cues.append({"at": at, "name": aud["sfx_for_punch"], "why": f"push-in {c['id']}"})
    manifest = json.loads((ROOT / "assets" / "sfx" / "manifest.json").read_text())
    for c in edit.get("sfx", []):
        info = manifest.get(c["name"], {})
        if info.get("broken"):
            sys.exit(f"sfx {c['name']}: {info['description']}")
        cue = {"at": c.get("at"), "name": c["name"], "db": c.get("db"), "why": c.get("why", "edit.json")}
        # A riser is placed by its peak, not its start: the peak lands on the cut frame and the
        # sound stops there (Blake, 2026-10-22: 'the riser needs to be at the end of the hook').
        if "peak_at" in c:
            cue["at"] = c["peak_at"] - info["peak"]
            cue["trim_at"] = info["peak"] + 0.1
        cues.append(cue)
    out = []
    for c in sorted(cues, key=lambda c: c["at"]):
        f = ROOT / "assets" / "sfx" / f"{c['name']}.mp3"
        if not f.exists():
            sys.exit(f"sfx sample missing: {f.name} — add a real sample to assets/sfx/, never synthesise one")
        if c["at"] >= total:
            continue
        db = c.get("db")
        if db is None:
            db = aud["sfx_db"].get(c["name"], aud["sfx_db"]["default"])
        # a cue may start before 0 (a 10s riser cresting at 8s): play it from part-way in
        out.append({"at": round(max(0, c["at"]), 3), "skip": round(max(0, -c["at"]), 3), "name": c["name"], "db": db,
                    "why": c["why"], "file": str(f), "trim": c.get("trim_at") or aud.get("sfx_trim", {}).get(c["name"])})
    return out


def main():
    job = job_dir(sys.argv[1])
    edit, style = load_edit(job)
    aud, fps = style["audio"], style["canvas"]["fps"]
    outd, build = job / "outputs", job / "graphics-build"
    base, speech = must_exist(outd / "base.mp4"), must_exist(outd / "speech.wav")
    total = duration(base)

    # ---- picture
    inputs, chain, last = ["-i", str(base)], [], "0:v"
    graphics = sorted(edit.get("graphics", []), key=lambda g: g["at"])
    bu = style["graphics"].get("blur_under")   # premium v3: the speaker goes soft under a versus / calls visual
    spans = [(g["at"], g["at"] + g["dur"]) for g in graphics if bu and g["kind"] in bu["kinds"]]
    if spans:
        en = "+".join(f"between(t,{a + 0.04:.3f},{b - 0.04:.3f})" for a, b in spans)
        chain.append(f"[0:v]gblur=sigma={bu['sigma']}:enable='{en}'[vb]")
        last = "vb"
    tr = transitions(edit, style)
    if tr:
        # Whip into the body on the hook cut (fast slide plus a horizontal smear) and a short shake at each
        # new beat: a 10% larger copy of the picture, offset per frame, laid over the cut for 0.35 s.
        W_, H_ = style["canvas"]["w"], style["canvas"]["h"]
        xs, ys, blur = [], [], []
        for T, kind in tr:
            d = f"(t-{T:.3f})"
            on = f"between(t,{T:.3f},{T + 0.35:.3f})"
            if kind == "whip":
                xs.append(f"{on}*(if(lt({d},0.14),150*(1-{d}/0.14),0)+14*sin(2*PI*20*{d})*exp(-{d}*11))")
                blur.append(f"between(t,{T:.3f},{T + 0.12:.3f})")
            else:
                xs.append(f"{on}*16*sin(2*PI*24*{d})*exp(-{d}*10)")
            ys.append(f"{on}*12*cos(2*PI*21*{d})*exp(-{d}*10)")
        ex, ey = "+".join(xs), "+".join(ys)
        en = "+".join(f"between(t,{T:.3f},{T + 0.35:.3f})" for T, _ in tr)
        chain.append(f"[{last}]split[tb][tt]")
        chain.append(f"[tt]scale={round(W_ * 1.1)}:{round(H_ * 1.1)},crop={W_}:{H_}:x='{(W_ * 0.05):.0f}+({ex})':y='{(H_ * 0.05):.0f}+({ey})'"
                     + (f",gblur=sigma=26:sigmaV=0.5:enable='{'+'.join(blur)}'" if blur else "") + "[tm]")
        chain.append(f"[tb][tm]overlay=0:0:enable='{en}'[vt]")
        last = "vt"
    for k, g in enumerate(graphics, start=1):
        clip = build / f"{g['id']}.mov"
        if not clip.exists():
            sys.exit(f"the {g['kind']} layer '{g['id']}' hasn't been rendered: run python3 scripts/pil_graphics.py {job.name}, then assemble again")
        clip = must_exist(clip)
        inputs += ["-i", str(clip)]
        chain.append(f"[{k}:v]setpts=PTS-STARTPTS+{g['at']:.3f}/TB[g{k}]")
        chain.append(f"[{last}][g{k}]overlay=0:0:eof_action=pass:enable='between(t,{g['at']:.3f},{g['at'] + g['dur'] + 0.4:.3f})'[v{k}]")
        last = f"v{k}"
    caps = build / "captions.mov"
    if style["captions"]["enabled"] and caps.exists():
        strip_y = json.loads((build / "captions.json").read_text())["strip_y"]
        k = len(graphics) + 1
        inputs += ["-i", str(caps)]
        chain.append(f"[{last}][{k}:v]overlay=0:{strip_y}:eof_action=pass[vc]")
        last = "vc"
    picture = outd / "picture.mp4"
    if chain:
        run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-an",
             "-t", f"{total:.3f}", "-r", str(fps), *video_codec(style["export"]["video_bitrate"], size_cap(style["export"].get("cap"), total)),
             "-pix_fmt", "yuv420p", str(picture)])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-i", str(base), "-c", "copy", str(picture)])
    if abs(duration(must_exist(picture)) - total) > 0.1:
        sys.exit("picture length drifted from base")

    # ---- audio
    speech = clean_voice(speech, aud, outd)
    m = measure(speech)
    ln = (f"loudnorm=I={aud['speech_lufs']}:TP={aud['true_peak_db']}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
          f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    cues = sfx_plan(job, edit, style, total)
    a_in, a_chain, mix = ["-i", str(speech)], [f"[0:a]{ln},aresample=48000,aformat=channel_layouts=stereo[sp]"], ["[sp]"]
    for i, c in enumerate(cues, start=1):
        a_in += ["-i", c["file"]]
        ms = int(c["at"] * 1000)
        trim = f"atrim=0:{c['trim']},afade=t=out:st={max(0, c['trim'] - 0.12):.3f}:d=0.12," if c.get("trim") else ""
        if c.get("skip"):
            trim = f"atrim=start={c['skip']:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.4," + trim
        a_chain.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{trim}volume={c['db']}dB,adelay={ms}|{ms}[s{i}]")
        mix.append(f"[s{i}]")
    music = edit.get("music")
    if music and music.get("file"):
        mi = len(cues) + 1
        fit = build / "music-fit.json"  # scripts/music_fit.py: start where the drop lands on the hook cut
        start = music.get("start_s", json.loads(fit.read_text())["start_in_track_s"] if fit.exists()
                          and json.loads(fit.read_text())["track"].endswith(music["file"].split("/")[-1]) else 0)
        music["start_s"] = start
        a_in += ["-ss", f"{start:.3f}", "-stream_loop", "-1", "-i", str(must_exist(job / music["file"]))]
        fo = aud["music_fade_out_s"]
        gain = music.get("db", aud["music_db"])
        if "music_under_speech_db" in aud and "db" not in music:  # set by loudness, not a fixed gain:
            mm = measure(job / music["file"])  # a fixed -24 dB left a hot track loud and a quiet one inaudible
            gain = round(aud["speech_lufs"] - aud["music_under_speech_db"] - float(mm["input_i"]), 1)
        a_chain.append(f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},"
                       f"volume={gain}dB,afade=t=out:st={max(0, total - fo):.3f}:d={fo}[mu]")
        mix.append("[mu]")
    # Room tone: a faint, steady bed under the whole track, so pauses and joins never drop to digital
    # silence (it sounds like the audio cutting out). Denoising, AAC on near-silence and hand-padded joins
    # all produced dead air on Base44 (25 Nov). -62 dBFS is below what a listener hears as noise.
    rt = aud.get("room_tone_db", -62)
    if rt is not None:
        ri = a_in.count("-i")
        a_in += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anoisesrc=color=brown:sample_rate=48000:amplitude=0.5:seed=7"]
        # brown noise at amplitude 0.5, low-passed, measures -20 dBFS RMS
        a_chain.append(f"[{ri}:a]lowpass=f=3000,aformat=channel_layouts=stereo,volume={rt + 20}dB[rt]")
        mix.append("[rt]")
    limit = 10 ** (aud["true_peak_db"] / 20)
    a_chain.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,"
                   f"alimiter=limit={limit:.4f}:level=disabled:attack=3:release=60,atrim=0:{total:.3f}[out]")
    mixwav = outd / "mix.wav"
    run(["ffmpeg", "-v", "error", "-y", *a_in, "-filter_complex", ";".join(a_chain), "-map", "[out]",
         "-ar", "48000", "-c:a", "pcm_s24le", str(mixwav)])
    must_exist(mixwav)
    (build / "audio-plan.json").write_text(json.dumps({"speech_in": m, "sfx": cues, "music": music}, indent=1))

    # ---- mux
    n = 1
    while (outd / f"draft_{n:02d}.mp4").exists():
        n += 1
    draft = outd / f"draft_{n:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(picture), "-i", str(mixwav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", style["export"]["audio_bitrate"], "-ar", "48000", "-shortest", "-movflags", "+faststart", str(draft)])
    must_exist(draft)
    print(f"{draft}\n{duration(draft):.2f}s · {len(graphics)} graphics · {len(cues)} sfx · music {'yes' if music else 'NONE'}")
    for c in cues:
        print(f"  sfx {c['at']:6.2f}  {c['name']:<18} {c['db']:>5} dB  ({c['why']})")


if __name__ == "__main__":
    main()
