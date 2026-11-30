"""Shared helpers for the reel_* stage scripts: job/style loading, probing, safe subprocess runs.

Every reel_* script takes a job (folder name under projects/, or a path) and reads one file,
projects/<job>/edit.json — the single source of truth for cuts, graphics, sfx and music.
"""
import base64
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
def video_codec(bitrate, cap=None):
    """Encoder args for a video pass. The Mac uses its hardware encoder; anywhere else libx264.
    REEL_VCODEC overrides. With cap (the final export), libx264 encodes at constant quality with a
    peak cap so a 60s reel lands around 25-35 MB instead of 100 MB (Base44 chat takes ~25 MB)."""
    codec = os.environ.get("REEL_VCODEC") or ("h264_videotoolbox" if sys.platform == "darwin" else "libx264")
    if codec == "libx264":
        if cap:
            return ["-c:v", codec, "-preset", "medium", "-crf", str(cap.get("crf", 21)),
                    "-maxrate", cap["max"], "-bufsize", cap.get("bufsize", cap["max"]), "-profile:v", "high"]
        return ["-c:v", codec, "-preset", "veryfast", "-b:v", bitrate]
    return ["-c:v", codec, "-b:v", cap["max"] if cap else bitrate]


FONT_FILES = {"display": "display", "ui": "ui", "ui-bold": "ui-bold", "serif-italic": "serif-italic"}


def font_file(kind, mac_path=None, mac_index=0):
    """(path, index) for a font. The Mac system font when it is there, otherwise the open-licence
    copy in assets/fonts/ (Inter, Gelasio), so every script runs the same off a Mac."""
    if mac_path and Path(mac_path).exists():
        return mac_path, mac_index
    for f in sorted((ROOT / "assets" / "fonts").glob(FONT_FILES[kind] + ".*")):
        if f.suffix.lower() in (".otf", ".ttf", ".ttc"):
            return str(f), 0
    sys.exit(f"font missing: assets/fonts/{FONT_FILES[kind]}.otf")


def pil_font(kind, size, mac_path=None, mac_index=0):
    from PIL import ImageFont
    path, index = font_file(kind, mac_path, mac_index)
    return ImageFont.truetype(path, size, index=index)


def display_font(style):
    """(path, index) of the caption face: the style's font when present, else assets/fonts/display.*."""
    cap = style["captions"]
    return font_file("display", cap.get("font_path"), cap.get("font_index", 0))


def font_face_css(css):
    """Graphics name their fonts with local(); where assets/fonts/ holds display.* / text.* those
    are embedded instead, so a render looks the same on a machine without the Mac fonts."""
    kinds = {"ttf": "truetype", "otf": "opentype", "woff2": "woff2"}
    for family, stem in (("TiB Display", "display"), ("TiB Text", "text")):
        for f in sorted((ROOT / "assets" / "fonts").glob(stem + ".*")):
            fmt = kinds.get(f.suffix.lstrip(".").lower())
            if not fmt:
                continue
            data = base64.b64encode(f.read_bytes()).decode()
            face = f'@font-face {{ font-family: "{family}"; src: url(data:font/{f.suffix.lstrip(".")};base64,{data}) format("{fmt}"); }}'
            css = re.sub(r'@font-face \{ font-family: "' + family + r'";[^}]*\}', lambda m: face, css, count=1)
            break
    return css


def job_dir(arg):
    p = Path(arg)
    if not p.is_dir():
        p = ROOT / "projects" / arg
    if not p.is_dir():
        sys.exit(f"job not found: {arg}")
    return p.resolve()


def brand_tokens():
    """The ```json block in brand.md is the machine-readable palette."""
    text = (ROOT / "brand.md").read_text()
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.S)
    return json.loads(m.group(1)) if m else {}


TASTES = ("blake", "benchmark")
PRESETS = ("calm", "standard", "energetic")
DEFAULT_TASTE, DEFAULT_PRESET = "blake", "standard"  # blake stays default until the side by side test picks a winner


def merge(base, over):
    """Deep merge an overlay into a style. A null in the overlay removes the key (switches a check off)."""
    for k, v in over.items():
        if k.startswith("_"):
            continue
        if v is None:
            base.pop(k, None)
        elif isinstance(v, dict) and isinstance(base.get(k), dict):
            merge(base[k], v)
        else:
            base[k] = v
    return base


def load_style(name, taste=None, preset=None):
    """The style, then the taste overlay (styles/<name>/tastes/<taste>.json), then for the benchmark
    taste the preset overlay (styles/<name>/presets/<preset>.json). edit.json picks them with
    "taste" and "preset"; blake ignores presets (his rules are one fixed look)."""
    sdir = ROOT / "styles" / name
    style = json.loads((sdir / "style.json").read_text())
    taste = taste or DEFAULT_TASTE
    preset = preset or DEFAULT_PRESET
    if taste not in TASTES:
        sys.exit(f"unknown taste {taste!r}: use one of {', '.join(TASTES)}")
    if (sdir / "tastes" / f"{taste}.json").exists():
        merge(style, json.loads((sdir / "tastes" / f"{taste}.json").read_text()))
    if taste == "benchmark":
        if preset not in PRESETS:
            sys.exit(f"unknown preset {preset!r}: use one of {', '.join(PRESETS)}")
        merge(style, json.loads((sdir / "presets" / f"{preset}.json").read_text()))
    style["taste"], style["preset"] = taste, (preset if taste == "benchmark" else "blake")
    tokens = brand_tokens()
    lookup = {re.sub(r"[^a-z]", "", k.lower()): v for k, v in tokens.items()}
    style["colours"] = {
        k: lookup.get(re.sub(r"[^a-z]", "", v.lstrip("$").lower()), v) if isinstance(v, str) else v
        for k, v in style.get("colours", {}).items()
    }
    return style


def is_hdr(src):
    trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer",
                          "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip().split(",")[0]
    return trc in ("arib-std-b67", "smpte2084")


def sdr_source(src):
    """iPhone HDR → normal video the way the iPhone itself shows it: Apple's own tone-mapping
    (avconvert, macOS). Blake, 2026-10-22: our LUT conversion 'looks pale… not like on my phone'
    — side by side it blew the window out and washed the skin; Apple's held both. Cached next to
    the clip. Off the Mac (no avconvert) the HDR LUT in grade_filters is the fallback."""
    import shutil
    if not is_hdr(src) or not shutil.which("avconvert"):
        return src
    out = Path(src).parent / ".sdr" / (Path(src).stem + ".mov")
    if not out.exists() or out.stat().st_mtime < Path(src).stat().st_mtime:
        out.parent.mkdir(exist_ok=True)
        # avconvert refuses iPhone files with their extra metadata tracks (exit 205): hand it the
        # picture track alone, stream-copied
        vid, tmp = out.parent / "v.mov", out.parent / "part.mov"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-map", "0:v:0", "-c", "copy", "-tag:v", "hvc1", str(vid)],
                       check=True)
        subprocess.run(["avconvert", "-s", str(vid), "-p", "PresetHighestQuality", "-o", str(tmp), "--replace"],
                       check=True, capture_output=True)
        vid.unlink()
        tmp.rename(out)
    return out


def grade_filters(src, style):
    """ffmpeg filters that turn a clip into graded Rec.709: iPhone HDR (HLG) through the HDR LUT,
    everything else through the look-only LUT (scripts/make_lut.py). Empty if the style has no look
    and the clip isn't HDR (sdr_source() normally hands over an already-converted clip)."""
    look = style.get("grade", {}).get("look")
    hdr = is_hdr(src)
    if not look and not hdr:
        return []
    if hdr:
        lut = ROOT / "assets" / "luts" / f"hlg-{look or 'clean'}.cube"
        pre = "scale=in_color_matrix=bt2020:in_range=tv:out_range=pc"
    else:
        lut = ROOT / "assets" / "luts" / f"sdr-{look}.cube"
        pre = "scale=out_range=pc"
    if not lut.exists():
        sys.exit(f"missing {lut.name} — run scripts/make_lut.py")
    return [pre, "format=rgb48le", f"lut3d=file='{lut}'"]


def quiet_frames(path, thr=None):
    """Per-20ms 'is the voice silent' mask for a clip's audio, and the threshold used. The threshold
    is the clip's own noise floor (10th percentile) + 12dB unless one is passed in — the QA gate
    passes the raw clip's, so the cutter and the gate agree on what silence is."""
    import numpy as np
    # Voice band only, so room hum and air-con don't read as speech.
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                          "-af", "highpass=f=150,lowpass=f=4000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = len(x) // 320
    db = 20 * np.log10(np.sqrt((x[:n * 320].reshape(n, 320) ** 2).mean(1)) + 1e-9)
    if thr is None:  # a noisy room (2026-10-21: voice only ~8dB over the hum) puts floor+12 above
        floor, voice = np.percentile(db, 10), np.percentile(db, 90)  # the voice: halfway caps it
        thr = float(min(floor + 12, (floor + voice) / 2))
    return db < thr, thr


def line_beats(g):
    """Moments inside a notebook card that land on a word: [(seconds into the card, "line"|"tick"|"strike")]."""
    out = []
    for ln in g.get("params", {}).get("lines", []):
        if ln.get("at") is not None:
            out.append((ln["at"], "line"))
        for kind in ("tick", "strike"):
            if ln.get(kind + "_at") is not None:
                out.append((ln[kind + "_at"], kind))
    return out


def to_output(edit, fps, t, end=False):
    """A source-clip second -> the edited timeline, using the same frame-rounded cut lengths as
    reel_cut.py. Cuts may be out of source order (a line pulled forward as the hook). A time that
    falls in a removed stretch snaps to the next kept moment (or, for an end, the last one before it)."""
    spans, t0 = [], 0.0
    for cut in edit["cuts"]:
        dur = max(1, round((cut["out"] - cut["in"]) * fps)) / fps
        spans.append((cut["in"], cut["in"] + dur, t0))
        t0 += dur
    for a, b, o in spans:
        if a <= t <= b:
            return round(o + t - a, 3)
    if end:
        before = [(b, o + b - a) for a, b, o in spans if b < t]
        return round(max(before)[1], 3) if before else 0.0
    after = [(a, o) for a, b, o in spans if a > t]
    return round(min(after)[1], 3) if after else round(t0, 3)


def src_words(job, src):
    """Source-clip words [{w, start, end}] from the job's WhisperX transcript. A word's end is capped
    0.9s after its start: WhisperX stretches the last word of a phrase across the pause after it."""
    stem = Path(src).stem
    for cand in (job / "transcript" / f"{stem}.json", job / "transcript" / "raw-whisperx" / f"{stem}.json"):
        if cand.exists():
            data = json.loads(cand.read_text())
            ws = data.get("word_segments") or [w for s in data["segments"] for w in s.get("words", [])]
            out = []
            for w in ws:
                if "start" not in w:
                    continue
                t = w["word"].strip()
                if out and re.match(r"^[,.]\d", t) and re.search(r"\d$", out[-1]["w"]):
                    out[-1]["w"] += t   # Whisper's split money: '$70' ',000' is one word, $70,000
                    out[-1]["end"] = min(w["end"], out[-1]["start"] + 0.9)
                    continue
                out.append({"w": t, "start": w["start"], "end": min(w["end"], w["start"] + 0.9)})
            return out
    return []


def _at_word(words, t):
    return min(range(len(words)), key=lambda i: abs(words[i]["start"] - t)) if words else None


def _phrase_end(words, i, pause):
    """End of the phrase word i sits in: the first word ending in punctuation, or before a pause."""
    while i + 1 < len(words) and not re.search(r"[.,!?;:]$", words[i]["w"]) and words[i + 1]["start"] - words[i]["end"] < pause:
        i += 1
    return words[i]["end"]


def _sentence(words, i, pause):
    """(start of the first word, end of the last word) of the sentence word i sits in."""
    a = i
    while a > 0 and not re.search(r"[.!?]$", words[a - 1]["w"]) and words[a]["start"] - words[a - 1]["end"] < pause:
        a -= 1
    b = i
    while b + 1 < len(words) and not re.search(r"[.!?]$", words[b]["w"]) and words[b + 1]["start"] - words[b]["end"] < pause:
        b += 1
    return words[a]["start"], words[b]["end"]


def auto_time(job, edit, style):
    """Graphics name only the word they're about (`word_src`, source seconds); every in and out
    point comes from the style's measured `timing` (Blake's four reference reels, 2026-10-20):
      big  — on screen `lead_s` before its word, off `hold_s` after its phrase ends (min/max length)
      note — hard cut in on the first word of the sentence holding its first line (at most
             `max_pre_s` early), out `hold_s` after the phrase holding its last line or mark;
             each line lands on its own word."""
    tm = style.get("timing")
    if not tm or not edit.get("cuts"):
        return
    words = src_words(job, edit["cuts"][0]["src"])
    if not words:
        return
    anims, nb = style.get("graphics", {}).get("big_anims", []), 0
    for g in edit.get("graphics", []):
        if g["kind"] == "big" and anims and "anim" not in g.get("params", {}):  # rotate entrances
            pick = anims[nb % len(anims)]
            if pick == "count" and not re.search(r"\d", g["params"].get("text", "")):
                pick = anims[(nb + 1) % len(anims)]
            g["params"]["anim"] = pick
            nb += 1
        b = tm.get(g["kind"])
        if not b:
            continue
        if g["kind"] in ("big", "pop", "lower3", "counter") and "word_src" in g:  # one key word, one span
            i = _at_word(words, g["word_src"])
            g["at_src"] = max(0.0, words[i]["start"] - b["lead_s"])
            end = _phrase_end(words, i, b["pause_s"]) + b["hold_s"]
            g["end_src"] = min(max(end, g["at_src"] + b["min_s"]), g["at_src"] + b["max_s"])
        lines = g.get("params", {}).get("lines", [])
        if g["kind"] == "note" and lines and all("word_src" in ln for ln in lines):
            first, last = _at_word(words, lines[0]["word_src"]), _at_word(words, lines[-1]["word_src"])
            start = _sentence(words, first, b["pause_s"])[0]
            if words[first]["start"] - start > b["max_pre_s"]:  # a long sentence: come in on the word nearest max_pre_s before the first line
                start = words[_at_word(words, words[first]["start"] - b["max_pre_s"])]["start"]
            g["at_src"] = start - b["lead_s"]
            # Out the moment the last thing on the card has been said — the end of that phrase, not
            # of its sentence. Blake on v4: a card held 8s over talk 'with nothing happening'.
            beats = [last] + [_at_word(words, ln[k + "_word_src"]) for ln in lines for k in ("tick", "strike") if k + "_word_src" in ln]
            g["end_src"] = _phrase_end(words, max(beats), b["pause_s"]) + b["hold_s"]
            if "max_tail_s" in b:  # a phrase that runs on (no comma for 5s) doesn't keep the card up
                g["end_src"] = min(g["end_src"], words[max(beats)]["end"] + b["max_tail_s"])
            for ln in lines:
                ln["at_src"] = words[_at_word(words, ln.pop("word_src"))]["start"] - b["line_lead_s"]
                for k in ("tick", "strike"):
                    if k + "_word_src" in ln:
                        ln[k + "_at_src"] = words[_at_word(words, ln.pop(k + "_word_src"))]["start"] - b[k + "_lead_s"]


def load_edit(job):
    """edit.json plus its style. Graphics may be timed in source seconds (`at_src`, `end_src`,
    straight off the transcript) instead of edited-timeline `at`/`dur` — they are converted here,
    so an outside agent never has to work out where a word lands after cutting."""
    edit = json.loads((job / "edit.json").read_text())
    style = load_style(edit.get("style", "premium"), edit.get("taste"), edit.get("preset"))
    fps = style["canvas"]["fps"]
    auto_time(job, edit, style)
    for g in edit.get("graphics", []):
        if "at_src" in g:
            g["at"] = to_output(edit, fps, g["at_src"])
            if "end_src" in g:
                g["dur"] = round(to_output(edit, fps, g["end_src"], end=True) - g["at"], 3)
            if "b_src" in g.get("params", {}):  # versus: the moment the second number is said
                g["params"]["b_t"] = round(to_output(edit, fps, g["params"].pop("b_src")) - g["at"], 3)
                g.setdefault("beats", []).append({"t": g["params"]["b_t"], "sfx": g.get("b_sfx", "impact-bass-2"), "db": -24, "why": "second number lands"})
            for ln in g.get("params", {}).get("lines", []):  # line times in source seconds too
                for k in ("at", "tick_at", "strike_at"):
                    if k + "_src" in ln:
                        ln[k] = round(to_output(edit, fps, ln.pop(k + "_src")) - g["at"], 3)
    cap = style.get("graphics", {}).get("step_max_s")
    if cap:  # step cards pop in and get out — 6s held on a card read as dead air (Blake, 23 Oct)
        for g in edit.get("graphics", []):
            if g["kind"] == "step" and g.get("dur", 0) > cap:
                g["dur"] = cap
    if style.get("timing"):  # one thing at a time: a graphic hard-cuts out as the next one lands
        gs = sorted((g for g in edit.get("graphics", []) if "at" in g and "dur" in g), key=lambda g: g["at"])
        for a, b in zip(gs, gs[1:]):
            if a["at"] + a["dur"] > b["at"]:
                a["dur"] = round(max(0.3, b["at"] - a["at"]), 3)
    return edit, style


def run(cmd, **kw):
    """Run and fail loudly — never trust a step's own narration (see CLAUDE.md non-negotiables)."""
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        sys.exit(f"FAILED ({r.returncode}): {' '.join(map(str, cmd))[:400]}\n{r.stdout[-1200:]}\n{r.stderr[-1500:]}")
    return r


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(r.stdout)


def video_dims(path):
    """Displayed width/height (rotation applied) and duration."""
    info = probe(path)
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        if "rotation" in sd:
            rot = int(sd["rotation"])
    if "rotate" in v.get("tags", {}):
        rot = int(v["tags"]["rotate"])
    if abs(rot) % 180 == 90:
        w, h = h, w
    return w, h, float(info["format"]["duration"])


def duration(path):
    return float(probe(path)["format"]["duration"])


def must_exist(path, min_bytes=1000):
    p = Path(path)
    if not p.exists() or p.stat().st_size < min_bytes:
        sys.exit(f"expected output missing or empty: {p}")
    return p
