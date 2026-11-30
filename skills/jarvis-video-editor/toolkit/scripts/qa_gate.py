#!/usr/bin/env python3
"""Measured QA gate — runs before any human sees a draft. Exit 1 on any FAIL.

Usage: python3 scripts/qa_gate.py <job> [draft.mp4] [--transcribe]

Only binary, measurable things live here (the taste review is a separate, later step):
container spec, A/V length, loudness and true peak, black frames, frozen stretches, duplicate
frames, caption safe zones, faces inside the frame and clear of captions, something on screen
by the hook deadline, pacing gaps, sound design present, an end card on the last beat.
--transcribe additionally re-transcribes the draft and checks every join still reads as the
planned sentences (slow; uses openai-whisper on the Mac, faster-whisper elsewhere).

Writes outputs/qa.json. Thresholds come from the active style, never from this file.
"""
import difflib
import hashlib
import json

import numpy as np
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from reel_common import ROOT, job_dir, line_beats, load_edit, probe, quiet_frames, run

rows = []


def check(name, status, detail):
    rows.append({"check": name, "status": status, "detail": detail})


_boxes = {}


def graphic_box(job, g):
    """Where a graphic actually paints, measured from its rendered clip's alpha once settled —
    a fixed per-kind zone was wrong as soon as a name tag was shorter than the zone allowed for."""
    if g["id"] not in _boxes:
        from PIL import Image
        clip, box = job / "graphics-build" / f"{g['id']}.mov", None
        if clip.exists():
            with tempfile.TemporaryDirectory() as td:
                png = Path(td) / "a.png"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, g['dur'] * 0.7):.2f}", "-i", str(clip),
                                "-vf", "alphaextract", "-frames:v", "1", str(png)], capture_output=True)
                if png.exists():
                    box = Image.open(png).convert("L").point(lambda v: 255 if v > 40 else 0).getbbox()
        _boxes[g["id"]] = list(box) if box else None
    return _boxes[g["id"]]


def ff_stderr(path, *args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), *args, "-f", "null", "-"],
                          capture_output=True, text=True).stderr


def main():  # noqa: C901
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    job = job_dir(args[0])
    edit, style = load_edit(job)
    outd = job / "outputs"
    draft = Path(args[1]) if len(args) > 1 else sorted(outd.glob("draft_*.mp4"))[-1]
    W, H, fps = style["canvas"]["w"], style["canvas"]["h"], style["canvas"]["fps"]
    safe, pacing, aud = style["safe"], style["pacing"], style["audio"]

    info = probe(draft)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    total = float(info["format"]["duration"])
    num, den = map(int, v["r_frame_rate"].split("/"))
    ok = (int(v["width"]), int(v["height"])) == (W, H) and abs(num / den - fps) < 0.01 and v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p"
    check("canvas", "PASS" if ok else "FAIL", f"{v['width']}x{v['height']} {num / den:.2f}fps {v['codec_name']} {v['pix_fmt']} (want {W}x{H} {fps}fps h264 yuv420p)")
    if not a:
        check("audio stream", "FAIL", "no audio stream")
    else:
        drift = abs(float(v.get("duration", total)) - float(a.get("duration", total)))
        check("a/v length", "PASS" if drift <= 0.1 else "FAIL", f"video and audio differ by {drift:.3f}s")

    err = ff_stderr(draft, "-af", "loudnorm=print_format=json")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if m:
        ln = json.loads(m.group(0))
        i, tp = float(ln["input_i"]), float(ln["input_tp"])
        lo, hi = aud["final_lufs_range"]
        check("loudness", "PASS" if lo <= i <= hi else "FAIL", f"{i:.1f} LUFS (want {lo} to {hi})")
        check("true peak", "PASS" if tp <= -1.0 else "FAIL", f"{tp:.1f} dBTP (want <= -1.0)")

    err = ff_stderr(draft, "-vf", "blackdetect=d=0.08:pix_th=0.06", "-an")
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    check("black frames", "PASS" if not blacks else "FAIL", "none" if not blacks else f"black at {', '.join(b[0] + 's' for b in blacks)}")

    err = ff_stderr(draft, "-vf", f"freezedetect=n=0.002:d={pacing['max_static_s']}", "-an")
    starts = re.findall(r"freeze_start: ([\d.]+)", err)
    durs = re.findall(r"freeze_duration: ([\d.]+)", err)
    check("frozen picture", "PASS" if not starts else "FAIL",
          f"nothing static for {pacing['max_static_s']}s+" if not starts else "; ".join(f"{s}s for {d}s" for s, d in zip(starts, durs + ['?'] * len(starts))))

    err = ff_stderr(draft, "-vf", "mpdecimate=hi=200:lo=100:frac=1", "-an", "-loglevel", "debug")
    kept, dropped = len(re.findall(r" keep pts", err)), len(re.findall(r" drop pts", err))
    if kept + dropped:
        ratio = dropped / (kept + dropped)
        check("duplicate frames", "PASS" if ratio < 0.08 else "FAIL", f"{ratio * 100:.1f}% exact repeats (judder shows at ~25%; fail above 8%)")

    # ---- captions inside the safe area
    capfile = job / "graphics-build" / "captions.json"
    units = json.loads(capfile.read_text())["units"] if capfile.exists() else []
    floor = max(H - safe["bottom"], style["captions"].get("y_max", 0) + 70)  # style may allow captions lower
    bad = [u for u in units if u["bbox"][0] < safe["side"] or u["bbox"][2] > W - safe["side"]
           or u["bbox"][1] < safe["top"] or u["bbox"][3] > floor]
    low = [u for u in units if u["bbox"][3] > H - safe["bottom"]]
    if units:
        check("caption safe zone", "FAIL" if bad else ("WARN" if low else "PASS"),
              "; ".join(f"{u['t0']:.2f}s '{u['text']}' box {u['bbox']}" for u in bad[:6]) if bad
              else (f"captions reach y={max(u['bbox'][3] for u in low)}, below Meta's {H - safe['bottom']} line — check they clear the ad's own text" if low
                    else f"{len(units)} units inside x {safe['side']}–{W - safe['side']}, y {safe['top']}–{H - safe['bottom']}"))
    elif style["captions"]["enabled"]:
        check("caption safe zone", "FAIL", "captions enabled in style but no caption track was built")

    # ---- faces: inside the frame, not under a caption
    tlfile = job / "transcript" / "timeline.json"
    tl = json.loads(tlfile.read_text()) if tlfile.exists() else {}
    takeovers = [(g["at"], g["at"] + g["dur"]) for g in edit.get("graphics", []) if g["kind"] in style["graphics"].get("takeovers", [])]
    cuts, band = tl.get("cuts", []), tl.get("card_band", tl.get("band", "bottom"))
    try:
        import cv2
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
        det = cv2.FaceDetectorYN.create(str(ROOT / "assets" / "vendor" / "face_detection_yunet_2023mar.onnx"), "", (W, H), 0.75)
        base = outd / "base.mp4"
        cap = cv2.VideoCapture(str(base if base.exists() else draft))
        problems, seen, sampled = [], 0, 0
        for c in cuts:
            for frac in (0.2, 0.5, 0.8):
                t = c["start"] + (c["end"] - c["start"]) * frac
                if any(a0 <= t < b0 for a0, b0 in takeovers):  # the face is meant to be covered here
                    continue
                cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
                okf, frame = cap.read()
                if not okf:
                    continue
                sampled += 1
                det.setInputSize((frame.shape[1], frame.shape[0]))
                found = det.detect(frame)[1]
                faces = [tuple(int(v) for v in f[:4]) for f in (found if found is not None else []) if f[2] >= W / 10]
                seen += bool(len(faces))
                unit = next((u for u in units if u["t0"] <= t < u["t1"]), None)
                for g in edit.get("graphics", []):
                    zone = graphic_box(job, g) if g["at"] <= t < g["at"] + g["dur"] else None
                    if zone and g["at"] <= t < g["at"] + g["dur"]:
                        for (x, y, w, h) in faces:
                            # eyes-to-chin core of the detection box; a headline clipping hair is fine
                            cx0, cy0, cx1, cy1 = x + w * 0.2, y + h * 0.25, x + w * 0.8, y + h * 0.95
                            if min(cx1, zone[2]) > max(cx0, zone[0]) and min(cy1, zone[3]) > max(cy0, zone[1]):
                                problems.append(f"{t:.2f}s graphic {g['id']} covers a face")
                for (x, y, w, h) in faces:
                    if x < 0 or y < 0 or x + w > W or y + h > H:
                        problems.append(f"{t:.2f}s face touches the frame edge")
                    if unit:
                        bx0, by0, bx1, by1 = unit["bbox"]
                        ix, iy = min(x + w, bx1) - max(x, bx0), min(y + int(h * 0.8), by1) - max(y, by0)
                        if ix > 0 and iy > 0:
                            problems.append(f"{t:.2f}s caption '{unit['text']}' sits over a face")
        cap.release()
        if sampled:
            status = "FAIL" if problems else ("PASS" if seen else "WARN")
            check("faces", status, "; ".join(problems[:6]) if problems else f"face found in {seen}/{sampled} sampled frames, none clipped or covered")
    except ImportError:
        check("faces", "WARN", "opencv not installed — face check skipped")

    # ---- no dead air: digital silence inside the edit sounds like the audio cutting out
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(draft), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    pcm = np.frombuffer(raw, np.int16)
    zero = np.concatenate([[0], (np.abs(pcm) < 2).astype(np.int8), [0]])
    edges = np.flatnonzero(np.diff(zero))
    holes = [(a / 16000, (b - a) / 16000) for a, b in zip(edges[::2], edges[1::2])
             if b - a >= 800 and a > 8000 and b < len(pcm) - 8000]  # 50 ms of nothing, away from the ends
    check("no dead silence", "PASS" if not holes else "FAIL",
          "room sound runs under every join" if not holes else
          f"{len(holes)} drop(s) to digital silence: " + "; ".join(f"{a:.2f}s for {d:.2f}s" for a, d in holes[:6])
          + ". Never pad a join with silence; widen the cut into the real pause instead")

    # ---- hook, pacing, sound, end card (from the plan)
    graphics = sorted(edit.get("graphics", []), key=lambda g: g["at"])
    first = min([g["at"] for g in graphics] + [u["t0"] for u in units] + [99])
    hook_g = any(g["kind"] in ("hook", "hooktitle") and g["at"] <= 0.05 for g in graphics)
    check("hook on frame one", "PASS" if hook_g else ("WARN" if first <= pacing["hook_deadline_s"] else "FAIL"),
          "hook graphic on screen from 0.00s" if hook_g else f"first on-screen text at {first:.2f}s; no hook graphic at 0s")
    # A cut hidden under a full-screen scene changes nothing the viewer sees; the scene's own beats do.
    seen_cuts = {c["start"] for c in cuts if not any(a0 < c["start"] < b0 for a0, b0 in takeovers)}
    beats = {round(g["at"] + b["t"], 3) for g in graphics for b in g.get("beats", [])}
    beats |= {round(g["at"] + t, 3) for g in graphics for t, _ in line_beats(g)}
    beats |= {t for c in cuts for t in c.get("pushes", [])}  # a push-in is a visible change
    beats |= {c["bw_at"] for c in cuts if c.get("bw_at") is not None}  # so is the drop to black and white
    events = sorted({0.0, total} | seen_cuts | beats | {g["at"] for g in graphics} | {g["at"] + g["dur"] for g in graphics})
    if "max_event_gap_s" in pacing:  # the calm preset has no pace floor: single takes win too
        gaps = [(a0, b0) for a0, b0 in zip(events, events[1:]) if b0 - a0 > pacing["max_event_gap_s"]]
        check("pacing", "PASS" if not gaps else "FAIL",
              f"a cut or graphic at least every {pacing['max_event_gap_s']}s" if not gaps
              else "no visual change for " + "; ".join(f"{b0 - a0:.1f}s from {a0:.1f}s" for a0, b0 in gaps))
    # ---- the premium rules (2026-11-10): nothing that looks like a presentation, everything inside
    # Instagram's UI-safe box, and a punch-in or cut often enough that his head never sits still
    gs = style["graphics"]
    if "banned_kinds" in gs:
        banned = [f"{g['id']} ({g['kind']})" for g in graphics if g["kind"] in gs["banned_kinds"] or g["kind"] not in gs["allowedKinds"]]
        check("no presentation graphics", "FAIL" if banned else "PASS",
              "banned: " + ", ".join(banned) if banned else f"{len(graphics)} graphics, all of kind {sorted(set(gs['allowedKinds']))}")
    ig = style.get("ig_safe")
    if ig:
        boxes = [(f"caption {u['t0']:.2f}s '{u['text']}'", u["bbox"]) for u in units]
        for g in graphics:
            if g["kind"] == "shot":
                from PIL import Image as _I
                im = _I.open(job / g["params"]["image"])
                bw = gs["shot"]["box_w"]
                bh = min(round(im.height * bw / im.width), gs["shot"].get("max_h", 900))
                boxes.append((f"shot {g['id']}", [(W - bw) // 2, gs["shot"]["y_top"], (W + bw) // 2, gs["shot"]["y_top"] + bh]))
        bx = job / "graphics-build" / "boxes.json"   # premium v3 visuals: where each one paints (pil_graphics.py)
        for gid, b in (json.loads(bx.read_text()) if bx.exists() else {}).items():
            if any(g["id"] == gid for g in graphics):
                boxes.append((f"visual {gid}", b))
        out_ = [f"{n} {b}" for n, b in boxes if b[0] < ig["x0"] or b[2] > ig["x1"] or b[1] < ig["y0"] or b[3] > ig["y1"]]
        check("instagram safe box", "FAIL" if out_ else "PASS",
              "; ".join(out_[:5]) if out_ else f"{len(boxes)} boxes inside x {ig['x0']}-{ig['x1']}, y {ig['y0']}-{ig['y1']} (clear of the top bar, the buttons and the caption rows)")
    if "max_head_run_s" in pacing:
        ec = edit["cuts"]  # a jump in the source is a visible change too; a punch split inside one line is not
        jump = lambda k: len(ec) == len(cuts) and abs(ec[k]["in"] - ec[k - 1]["out"]) > 0.002
        changes = [c["start"] for k, c in enumerate(cuts) if k and (c["layout"] != cuts[k - 1]["layout"] or c["src"] != cuts[k - 1]["src"] or jump(k))]
        marks = sorted({0.0, total} | set(changes) | {t for g in graphics for t in (g["at"], g["at"] + g["dur"])})
        run_ = max((b0 - a0, a0) for a0, b0 in zip(marks, marks[1:]))
        check("head never sits still", "PASS" if run_[0] <= pacing["max_head_run_s"] else "FAIL",
              f"longest stretch with no punch-in, cut-away or pop-in {run_[0]:.1f}s from {run_[1]:.1f}s (max {pacing['max_head_run_s']}s for {style['preset']})")
    # ---- the clean-reel rules: what made the Base44 edits feel forced or inconsistent
    if style["captions"].get("fixed_size") and units:
        sizes = sorted({u["size"] for u in units})
        check("caption size locked", "PASS" if len(sizes) == 1 else "FAIL", f"every caption {sizes[0]}px" if len(sizes) == 1 else f"captions vary {sizes}px — one size, split long phrases instead")
    if "min_join_gap_s" in pacing and (outd / "speech.wav").exists():
        # Measured in the cut audio, not read off the transcript (WhisperX stretches a word's end
        # across the pause after it, so word times both hide dead air and invent tight joins).
        # +8dB over the cutter's line: a word's room tail ~20dB under speech sounds like air. The
        # cutter keeps those tails (cutting at them clips fricatives); the ear counts them as a pause.
        thr = min(quiet_frames(job / src)[1] for src in {c["src"] for c in edit["cuts"]}) + 8
        quiet, _ = quiet_frames(outd / "speech.wav", thr)
        n = len(quiet)
        tight = []
        ecs = edit["cuts"]
        for ck, c1 in enumerate(cuts[1:], start=1):
            if len(ecs) == len(cuts) and ecs[ck]["src"] == ecs[ck - 1]["src"] and abs(ecs[ck]["in"] - ecs[ck - 1]["out"]) < 0.002:
                continue  # a punch-in split inside one running sentence: the same audio carries on, nothing was joined
            k = min(n - 1, round(c1["start"] / 0.02))
            lo_, hi_ = k, k
            while lo_ > 0 and quiet[lo_ - 1]:
                lo_ -= 1
            while hi_ < n and quiet[hi_]:
                hi_ += 1
            air = (hi_ - lo_) * 0.02
            if air < pacing["min_join_gap_s"]:
                tight.append(f"{c1['start']:.2f}s ({air:.2f}s)")
        check("breath at joins", "PASS" if not tight else "FAIL", f"every join keeps >= {pacing['min_join_gap_s']}s of air" if not tight else "words butt together at " + ", ".join(tight[:6]))
    if "wpm_range" in pacing and tl.get("words"):
        wpm = len(tl["words"]) / max(1.0, tl["words"][-1]["end"] - tl["words"][0]["start"]) * 60
        lo_, hi_ = pacing["wpm_range"]
        per = total / max(1, len(cuts))
        check("pace", "PASS" if lo_ <= wpm <= hi_ else "WARN", f"{wpm:.0f} wpm, a cut every {per:.1f}s (want {lo_}-{hi_} wpm)")
    if "max_punches" in pacing:
        n_p = sum(len(c.get("pushes", [])) for c in cuts)
        bw_s = sum(c.get("bw_s", 0) for c in cuts)
        ok_ = n_p <= pacing["max_punches"] and bw_s <= pacing["max_bw_s"]
        check("emphasis budget", "PASS" if ok_ else "FAIL", f"{n_p} push-ins (max {pacing['max_punches']}), {bw_s:.1f}s black and white (max {pacing['max_bw_s']}s)")
    if "max_graphic_gap_s" in pacing:  # the refs put a visual up every ~5s; a bare stretch reads as unedited
        marks = sorted([0.0, total] + [t for g in graphics for t in (g["at"], g["at"] + g["dur"])])
        bare = max(b0 - a0 for a0, b0 in zip(marks, marks[1:]))
        check("visual density", "PASS" if bare <= pacing["max_graphic_gap_s"] else "FAIL",
              f"{len(graphics)} graphics, longest stretch without one {bare:.1f}s (max {pacing['max_graphic_gap_s']}s)")
    if "max_big" in pacing:  # Blake on v6: a pop-up over her head every few seconds is overkill
        nb = sum(1 for g in graphics if g["kind"] == "big")
        cap_n = max(1, round(total / pacing["max_big"]["per_s"]))
        check("pop-up budget", "PASS" if nb <= cap_n else "FAIL", f"{nb} big pop-ups (max {cap_n}, one per {pacing['max_big']['per_s']}s)")
    nt = style.get("timing", {}).get("note", {})
    if "max_s" in nt:  # Blake on v4: a card that sits over her talking with nothing landing is dead air
        cards = [g for g in graphics if g["kind"] == "note"]
        worst = []
        for g in cards:
            beats = sorted([0.0, g["dur"]] + [b for b, _ in line_beats(g)])
            still = max(b - a for a, b in zip(beats, beats[1:]))
            if g["dur"] > nt["max_s"] or still > nt["max_still_s"]:
                worst.append(f"{g['id']} {g['dur']:.1f}s long, {still:.1f}s with nothing new")
        check("card length", "FAIL" if worst else "PASS",
              "; ".join(worst) if worst else f"{len(cards)} cards, each under {nt['max_s']}s with something landing every {nt['max_still_s']}s")
    plan = job / "graphics-build" / "audio-plan.json"
    cues = json.loads(plan.read_text())["sfx"] if plan.exists() else []
    density = max([sum(1 for c in cues if t <= c["at"] < t + 10) for t in range(0, int(total) + 1)] or [0])
    if aud.get("sfx") == "off":
        check("sound effects", "PASS" if not [c for c in cues if c.get("why", "").startswith(("graphic", "push"))] else "WARN",
              f"off for the {style['preset']} preset ({len(cues)} hand-placed cues)")
    else:
        check("sound effects", "PASS" if cues and density <= aud["max_sfx_per_10s"] else ("FAIL" if not cues else "WARN"),
              f"{len(cues)} cues, busiest 10s has {density} (cap {aud['max_sfx_per_10s']})")
    need = aud.get("music", "required")  # required (blake) | recommended | optional (calm)
    has = bool(edit.get("music"))
    library = [f for f in (ROOT / "music").rglob("*") if f.suffix.lower() in (".mp3", ".wav", ".m4a", ".aac", ".flac")]
    if need == "required" and not has and not library:
        need = "recommended"   # nothing licensed to pick from yet: a warning, not a failure the editor can't fix
    check("music bed", "PASS" if has or need == "optional" else ("FAIL" if need == "required" else "WARN"),
          "present" if has else (f"none, which is fine for the {style['preset']} preset" if need == "optional"
                                 else ("none, and the music library is empty: add licensed songs to music/<Mood>/ (this taste wants one on every video)" if not library
                                       else "none: add a licensed song with scripts/music_pick.py <job> --mood <mood>, or ship without and say so")))
    if edit.get("music", {}).get("file"):  # Blake 2026-10-22: 'why do you keep using the same background song?'
        def digest(f):
            return hashlib.sha1(f.read_bytes()).hexdigest() if f.is_file() else None
        mine = digest(job / edit["music"]["file"])
        twins = []
        for other in (ROOT / "projects").glob("*/edit.json"):
            if other.parent == job:
                continue
            m = (json.loads(other.read_text()).get("music") or {}).get("file")
            if m and digest(other.parent / m) == mine:
                twins.append(other.parent.name)
        check("music not reused", "FAIL" if twins else "PASS",
              f"same track as {', '.join(sorted(twins)[:4])}{'…' if len(twins) > 4 else ''} — every video needs its own song: music_pick.py <job> --mood <mood> --swap"
              if twins else "this job's track is used by no other job")
    names = [c["name"] for c in cues]
    if names and aud.get("sfx", "full") == "full":  # SFX rotate: no one sound carries the edit, and the palette differs from the last job
        # (light sound is only the hook turn and big punch-ins, a handful of cues, so rotation doesn't apply)
        top = max(set(names), key=names.count)
        share = names.count(top) / len(names)
        palette = sorted(set(names))
        log = ROOT / "assets" / "sfx" / "palettes.json"
        seen = json.loads(log.read_text()) if log.exists() else {}
        same_as = [j for j, p in seen.items() if j != job.name and p == palette]
        seen[job.name] = palette
        log.write_text(json.dumps(seen, indent=1))
        # short edits have few cues: one sound used twice in five is not one sound carrying the edit
        ok = (share <= 0.35 or (len(names) < 8 and names.count(top) <= 2)) and not same_as
        check("sfx rotated", "PASS" if ok else "FAIL",
              f"'{top}' is {share:.0%} of cues (max 35%)" + (f"; identical palette to {same_as[0]}" if same_as else "")
              + f"; {len(palette)} different sounds")
    # ---- premium v2 (2026-11-11): captions that move, one keyword a phrase, every sound on something visible
    capst = style["captions"]
    multi = [u for u in units if len(u.get("words", [])) > 1]
    if capst.get("pop") and units:
        moving = [u for u in multi if len({w["t"] for w in u["words"]}) > 1]
        okp = not multi or len(moving) / len(multi) >= 0.8
        check("captions pop word by word", "PASS" if okp and all("words" in u for u in units) else "FAIL",
              f"{len(moving)}/{len(multi)} multi-word captions land one word at a time (spring {capst['pop']['from']}->{capst['pop']['peak']}->1 over {capst['pop']['s']}s)")
        longest = max(len(u["text"].split()) for u in units)
        check("caption length", "PASS" if longest <= capst["max_words"] + 1 else "FAIL", f"longest caption {longest} words (style max {capst['max_words']}, +1 for a joined little word)")
    if capst.get("hero_max") is not None and units:
        over = [u for u in units if sum(w["hero"] for w in u.get("words", [])) > capst["hero_max"]]
        n_h = sum(1 for u in units if any(w["hero"] for w in u.get("words", [])))
        share = n_h / len(units)
        check("one keyword a caption", "FAIL" if over or share > 0.4 else ("WARN" if n_h == 0 else "PASS"),
              "; ".join(f"{u['t0']:.2f}s '{u['text']}'" for u in over[:5]) if over else f"{n_h}/{len(units)} captions carry a highlighted word ({share:.0%}; over 40% and nothing stands out)")
    if aud.get("sfx_event_pools") and cues:
        ev = [c["start"] for c in cuts] + [t for c in cuts for t in c.get("pushes", [])] + [g["at"] for g in graphics]
        ev += [g["at"] + b["t"] for g in graphics for b in g.get("beats", [])]
        ev += [w["t"] for u in units for w in u.get("words", []) if w["hero"]]
        loose = [c for c in cues if c["name"] != "riser" and not c.get("skip") and min(abs(c["at"] - e) for e in ev) > 0.15]
        per18 = len(cues) / total * 18
        check("sfx on visible events", "FAIL" if loose else "PASS",
              "; ".join(f"{c['at']:.2f}s {c['name']} ({c['why']})" for c in loose[:5]) + " sit on nothing" if loose
              else f"all {len(cues)} cues sit on a cut, punch-in, pop-in or keyword ({per18:.1f} per 18s; ~8 reads as designed)")
    if gs.get("max_visuals_per_min") and graphics:   # premium v3: a few visuals, each up briefly
        body = [g for g in graphics if g["kind"] not in ("hooktitle", "cta")]  # the hook title and end card frame the ad; they aren't mid-video visuals
        per_min = len(body) / total * 60
        longv = [f"{g['id']} {g['dur']:.1f}s" for g in graphics if g["dur"] > gs.get(g["kind"], {}).get("max_s", 99) + 0.05]
        share = sum(g["dur"] for g in body if g["kind"] in gs.get("takeovers", [])) / total
        okv = per_min <= gs["max_visuals_per_min"] and not longv and share <= 0.25
        check("visuals brief and few", "PASS" if okv else "FAIL",
              "; ".join(longv) + " too long" if longv else f"{len(body)} visuals ({per_min:.1f}/min, max {gs['max_visuals_per_min']}); his face is covered {share:.0%} of the video (max 25%)")
    cta = any(g["kind"] == "cta" and g["at"] + g["dur"] >= total - 1.0 for g in graphics)
    if "cta" in style["graphics"]["allowedKinds"]:
        check("end card", "PASS" if cta else "WARN", "cta card holds to the end" if cta else "no cta graphic on the final beat")

    hidden_caps = any(g.get("hide_captions", g["kind"] in style["graphics"].get("hides_captions", [])) for g in graphics)
    if "--transcribe" in sys.argv and tlfile.exists():
        planned = [re.sub(r"[^a-z0-9']", "", w["w"].lower()) for w in json.loads(tlfile.read_text())["words"]]
        if units and all("words" in u for u in units) and not hidden_caps:
            # what the viewer READS (captions, after the mishear fixes) against what a second listener hears:
            # catches a clipped word and a wrong caption with one check
            planned = [re.sub(r"[^a-z0-9']", "", w["w"].lower()) for u in units for w in u["words"]]
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "d.wav"
            run(["ffmpeg", "-v", "error", "-y", "-i", str(draft), "-vn", "-ac", "1", "-ar", "16000", str(wav)])
            # openai-whisper medium.en in-process: whisperx's aligner crashes on this Mac (torchcodec, Nov 2026)
            # A second, different listener than the cutter used. openai-whisper medium.en where it is
            # installed (the Mac); faster-whisper medium.en everywhere else (Base44, Linux).
            try:
                import whisper
                res = whisper.load_model("medium.en").transcribe(str(wav), language="en", condition_on_previous_text=False, fp16=False)
                texts = [sg["text"] for sg in res["segments"]]
            except ImportError:
                from faster_whisper import WhisperModel
                segs_, _ = WhisperModel(os.environ.get("REEL_CHECK_MODEL", "medium.en"), device="cpu", compute_type="int8").transcribe(
                    str(wav), language="en", condition_on_previous_text=False)
                texts = [sg.text for sg in segs_]
            heard = [re.sub(r"[^a-z0-9']", "", w.lower()) for t_ in texts for w in t_.split()]
        def tokens(ws):  # '$5' ',000' and '5,000' and 'gonna'/'going to' are the same words to a listener
            out = []
            for w in ws:
                w = {"gonna": "going", "ok": "okay", "k": "k"}.get(w, w)
                if out and w.isdigit() and out[-1].isdigit() and len(w) == 3:
                    out[-1] += w
                elif w:
                    out.append(w)
            return out
        pl, hd = tokens(planned), tokens(heard)
        if "--show-diff" in sys.argv:
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, pl, hd).get_opcodes():
                if tag != "equal":
                    print(f"    {tag:<8} planned {' '.join(pl[i1:i2])!r} heard {' '.join(hd[j1:j2])!r}")
        sm = difflib.SequenceMatcher(None, pl, hd)
        # scored on letters, not tokens: 'up front'/'upfront' and 'no brainer'/'no-brainer' are the same sound,
        # and a clipped or missing word still drops whole runs of letters
        ratio = difflib.SequenceMatcher(None, "".join(pl), "".join(hd), autojunk=False).ratio()
        check("joins read as sentences", "PASS" if ratio >= 0.9 else "FAIL", f"{ratio * 100:.0f}% of the captioned words heard in order by a second transcriber (want >= 90%)")
        # A word the plan has but the re-listen doesn't, right at a cut edge, is the clipped-word tell
        # (Blake's #1 note). It can also be a mishear, so it's a WARN that names the word: go and check it.
        tlw = [w for w in json.loads(tlfile.read_text())["words"] if re.sub(r"[^a-z0-9']", "", w["w"].lower())]
        gone = {i for tag, i1, i2, _, _ in sm.get_opcodes() if tag == "delete" for i in range(i1, i2)}
        edges = []
        for c in cuts:
            inside = [i for i, w in enumerate(tlw) if c["start"] - 0.01 <= w["start"] < c["end"]]
            for i in inside[:1] + inside[-1:]:
                if i in gone:
                    edges.append(f"{tlw[i]['start']:.2f}s '{tlw[i]['w']}' ({c['id']})")
        check("no clipped words at cuts", "WARN" if edges else "PASS",
              "not heard on the re-listen: " + ", ".join(sorted(set(edges))[:8]) if edges else f"first and last word of all {len(cuts)} cuts heard in the finished audio")

    fails = [r for r in rows if r["status"] == "FAIL"]
    (outd / "qa.json").write_text(json.dumps({"draft": draft.name, "duration": total, "taste": style["taste"], "preset": style["preset"], "passed": not fails, "checks": rows}, indent=1))
    print(f"QA {draft.name} ({total:.2f}s) · taste {style['taste']} · preset {style['preset']}")
    for r in rows:
        print(f"  {r['status']:<4}  {r['check']:<24} {r['detail']}")
    print("GATE: " + ("PASS" if not fails else f"FAIL ({len(fails)})"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
