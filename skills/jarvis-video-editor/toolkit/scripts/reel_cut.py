#!/usr/bin/env python3
"""Stage 1 executor — turn edit.json's cut list into a base picture, a speech track and a
timeline-remapped word transcript.

Usage: python3 scripts/reel_cut.py <job>

Reads   projects/<job>/edit.json   cuts: [{id, src, in, out, layout?, zoom?, focus?, crop?, text?}]
        projects/<job>/transcript/<src stem>.json   WhisperX output with word_segments
Writes  outputs/base.mp4           video only, canvas-sized, CFR
        outputs/speech.wav         unprocessed dialogue, sample-aligned to base.mp4
        transcript/timeline.json   every kept word on the edited timeline — downstream reads this

Layouts (style.layouts): fill = cover-crop on the focus point; tight = fill with the style's
punch-in zoom; blurfill = whole source frame (optionally zoomed) over a blurred copy (for sources that can't be
cropped to 9:16 without losing a face). A cut with no layout takes the next one in the style
cycle, so consecutive cuts alternate framing and every hard cut reads as a deliberate move.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from reel_common import grade_filters, sdr_source, ROOT, duration, job_dir, load_edit, must_exist, quiet_frames, run, video_codec, video_dims


CHIN = 0.42  # chin sits about this fraction of the detector's box height below the box centre (0.3 put captions on the chin — Blake, 2026-10-08)


def even(x):
    return int(round(x / 2) * 2)


def find_face(src, t, crop):
    """[centre x, centre y, box height] of the face(s) in the source frame at time t, as
    fractions — None if no face. Similar-sized faces return the midpoint between them."""
    try:
        import cv2
    except ImportError:
        return None
    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "f.png"
        vf = ["-vf", "crop={}:{}:{}:{}".format(*crop)] if crop else []
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(src), *vf, "-frames:v", "1", str(png)])
        img = cv2.imread(str(png))
    if img is None:
        return None
    h, w = img.shape[:2]
    cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    det = cv2.FaceDetectorYN.create(str(ROOT / "assets" / "vendor" / "face_detection_yunet_2023mar.onnx"), "", (w, h), 0.75)
    found = det.detect(img)[1]
    if found is None:
        return None
    faces = sorted(found, key=lambda f: -f[2] * f[3])
    keep = [f for f in faces if f[2] >= faces[0][2] * 0.6]
    cx = float(sum(f[0] + f[2] / 2 for f in keep)) / len(keep) / w
    cy = float(sum(f[1] + f[3] / 2 for f in keep)) / len(keep) / h
    fh = float(sum(f[3] for f in keep)) / len(keep) / h
    return [round(cx, 3), round(cy, 3), round(fh, 3)]


def video_filter(cut, style, sw, sh):
    W, H, fps = style["canvas"]["w"], style["canvas"]["h"], style["canvas"]["fps"]
    lay = style["layouts"]
    chain = [f"fps={fps}"]  # normalise VFR phone footage before anything frame-count sensitive
    if cut.get("hflip"):  # un-mirror selfie-camera footage so background text reads the right way
        chain.append("hflip")
    if cut.get("crop"):
        cw, ch, cx, cy = cut["crop"]
        chain.append(f"crop={cw}:{ch}:{cx}:{cy}")
        sw, sh = cw, ch
    layout = cut["layout"]
    fx, fy = cut.get("focus", lay["focus"])
    if layout == "blurfill":
        s_bg = max(W / sw, H / sh)
        bw, bh = even(sw * s_bg), even(sh * s_bg)
        z = cut.get("zoom", 1.0)  # >1 punches in on the sharp layer, cropping its sides
        fw, fh = even(W * z), even(sh * W * z / sw)
        cw, chh = W, min(fh, H)
        cx = max(0, min(fw - cw, int(fx * fw - cw / 2)))
        cy = max(0, min(fh - chh, int(fy * fh - chh / 2)))
        y = max(0, min(H - chh, int(cut.get("y", (H - chh) * 0.35))))
        pre = ",".join(chain)
        return (
            f"[0:v]{pre},split[a][b];"
            f"[a]scale={bw}:{bh},crop={W}:{H},gblur=sigma={lay['blurfill_sigma']},"
            f"eq=brightness={lay['blurfill_dim']}[bg];"
            f"[b]scale={fw}:{fh},crop={cw}:{chh}:{cx}:{cy}[fg];[bg][fg]overlay=0:{y},format=yuv420p[v]"
        )
    zoom = cut.get("zoom", lay["tight_zoom"] if layout == "tight" else 1.0)
    s = max(W / sw, H / sh) * zoom
    SW, SH = even(sw * s), even(sh * s)
    x = max(0, min(SW - W, int(fx * SW - W / 2)))
    if not cut.get("face"):
        y = max(0, min(SH - H, int(fy * SH - H / 2)))
        chain += [f"scale={SW}:{SH}", f"crop={W}:{H}:{x}:{y}", "format=yuv420p"]
        return "[0:v]" + ",".join(chain) + "[v]"
    # Put the face at its target height as far as the crop allows — the picture always fills the
    # frame. (Sliding it up and filling the gap was tried three ways on 2026-10-07 — flat brand
    # colour, smeared edge, mirrored blur — and every one read as a defect. Don't bring it back;
    # when the face sits low, the text moves to the space above it instead. See `band` in main.)
    fx, fy = cut["face"][:2]
    x = max(0, min(SW - W, int(fx * SW - W / 2)))
    y = max(0, min(SH - H, int(fy * SH - cut.get("face_at", lay["face_at"]) * H)))
    if cut.get("_pin_head") and len(cut["face"]) > 2:
        # Text above the face: a punch-in grows the head downward from a fixed hairline, so the
        # caption line can sit the same distance above every cut instead of clearing the tightest.
        SH0 = even(sh * max(W / sw, H / sh))
        top_src = fy - cut["face"][2] * 0.75
        head_top = top_src * SH0 - max(0, min(SH0 - H, int(fy * SH0 - cut.get("face_at", lay["face_at"]) * H)))
        y = max(0, min(SH - H, int(top_src * SH - head_top)))
    if cut.get("_pin_chin") is not None and len(cut["face"]) > 2:
        # Captions on the chest: a punch-in grows the head upward from a fixed chin, so the gap
        # between chin and caption line is the same on every cut.
        y = max(0, min(SH - H, int((fy + cut["face"][2] * CHIN) * SH - cut["_pin_chin"])))
    if len(cut["face"]) > 2:
        box, centre = cut["face"][2] * SH, fy * SH - y
        cut["_head"] = [int(centre - box * 0.75), int(centre + box * 0.5)]  # hairline-ish to chin, canvas px
    chain += [f"scale={SW}:{SH}", f"crop={W}:{H}:{x}:{y}", "format=yuv420p"]
    return "[0:v]" + ",".join(chain) + "[v]"


def ease_out(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def ease_in_out(p):
    p = min(1.0, max(0.0, p))
    return 4 * p ** 3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2


def zoom_at(t, dur, cut, mo):
    """The camera move for one cut, as a zoom factor over its base framing. A cut is a plain cut —
    the camera only moves while she talks: a slow drift, plus eased push-ins that land on key
    words and settle back before the next cut (never a zoom on, into or across a cut)."""
    a, b = bw_window(cut, dur)
    if a == 0 and b >= dur:  # the serious line, as its own shot: one slow push the whole way
        return 1 + mo["bw_push"] * ease_in_out(t / dur)
    z, since = 1.0, 0.0
    if mo["settle"] and cut.get("_first", True):  # each shot lands a touch tight and eases out (refs: frame one, and every return from a card)
        z = 1 + mo["settle"] * (1 - ease_out(t / mo["settle_s"]))
    for s0 in cut.get("_settles", []):
        if t >= s0:
            z, since = 1 + mo["settle_on_return"] * (1 - ease_out((t - s0) / mo["settle_s"])), s0
    z *= 1 + min(mo["drift_max"], mo["drift_per_s"] * (t - since))  # a slow steady push, restarting with the shot
    for p0, p1, amt in cut.get("_pushes", []):
        up, down = mo["push_in_s"], mo["push_out_s"]
        if p0 <= t < p1 + down:
            k = ease_in_out((t - p0) / up) if t < p1 else 1 - ease_in_out((t - p1) / down)
            z *= 1 + amt * k
    if a <= t < b:  # black and white inside a shot: push in through the line, snap back after
        z *= 1 + mo["bw_push"] * ease_in_out((t - a) / (b - a))
    return z


EMPHASIS = set("""never always every biggest hidden wrong completely honestly significant entire only real
truth risk risks profit margin premium commodity cheap advantage exactly problem mistake secret""".split())


PLAIN = {"that", "this", "with", "your", "they", "them", "then", "there", "their", "what", "when", "where", "which",
         "just", "into", "from", "have", "been", "were", "will", "would", "could", "should", "about", "because",
         "like", "really", "going", "know", "think", "it's", "that's", "you're", "we're", "doesnt", "dont"}


def plan_pushes(cuts, words_of, mo, hero):
    """Pick the push-ins: words with a number, $ or %, the job's hero words, then strong words —
    at most one every `push_every_s` of output, each landing on its word and easing back out
    before its sentence (or the cut) ends. A cut's `punch` (source seconds) forces one there."""
    cands, t0 = [], 0.0
    for ci, cut in enumerate(cuts):
        dur = cut["out"] - cut["in"]
        ws = [w for w in words_of(cut) if cut["in"] - 0.03 <= w["start"] < cut["out"] - 0.08]
        for wi, w in enumerate(ws):
            bare = re.sub(r"[^a-z0-9%$]", "", w["word"].lower())
            score = 3 if re.search(r"\d|%|\$", bare) or bare in hero else 2 if bare in EMPHASIS else \
                1 if len(bare) >= 4 and bare not in PLAIN else 0  # any content word: only the energetic preset goes this low
            if cut.get("punch") is not None and abs(w["start"] - cut["punch"]) < 0.05:
                score = 9
            if not score:
                continue
            land = w["start"] - cut["in"]
            p0 = land - mo["push_in_s"] * 0.8  # the push arrives as the word does
            end = next((x["end"] for x in ws[wi:] if re.search(r"[.!?,]$", x["word"].strip())), ws[-1]["end"]) - cut["in"]
            p1 = min(max(land + mo["push_hold_min_s"], end), land + mo["push_hold_max_s"], dur - mo["push_out_s"] - 0.1)
            if p0 < 0.3 or p1 - land < mo["push_hold_min_s"] * 0.6:
                continue  # too close to a cut to move without touching it
            amt = mo["push_number"] if score == 3 and re.search(r"\d", bare) else mo["push"]
            cands.append((score, t0 + p0, ci, (round(p0, 3), round(p1, 3), amt)))
        t0 += dur
    chosen = []
    for score, at, ci, push in sorted(cands, key=lambda c: (-c[0], c[1])):
        if len(chosen) >= mo.get("max_pushes", 10 ** 6):  # premium: at most 3 big punch-ins a reel
            break
        if score < mo.get("push_min_score", 0):
            continue
        if all(abs(at - a2) >= mo["push_every_s"] for _, a2, _, _ in chosen):
            chosen.append((score, at, ci, push))
    for cut in cuts:
        cut["_pushes"] = []
    for _, at, ci, push in sorted(chosen, key=lambda c: c[1]):
        cuts[ci]["_pushes"].append(push)
    return len(chosen)


def bw_window(cut, dur):
    """`bw: true` is the whole cut; `bw: [from, to]` (source seconds) is one line inside it."""
    bw = cut.get("bw")
    if not bw:
        return (dur, dur)
    if bw is True:
        return (0.0, dur)
    return (max(0.0, bw[0] - cut["in"]), min(dur, bw[1] - cut["in"]))


def render_motion(src, cut, style, sw, sh, frames, vout):
    """Fill/tight cuts for a style with a `motion` block: one subpixel resample straight from the
    source per frame (no ffmpeg zoompan — its integer rounding shakes). The zoom is anchored on the
    chin, so the head grows upward and the gap above the captions never changes."""
    import cv2
    import numpy as np
    W, H, fps = style["canvas"]["w"], style["canvas"]["h"], style["canvas"]["fps"]
    lay, mo = style["layouts"], style["motion"]
    src = sdr_source(src)
    pre = [f"fps={fps}"] + grade_filters(src, style) + (["hflip"] if cut.get("hflip") else [])
    fx, fy, fh = (cut.get("face") or [*lay["focus"], 0.3])[:3]
    if cut.get("crop"):
        cw, ch, cx, cy = cut["crop"]
        pre.append(f"crop={cw}:{ch}:{cx}:{cy}")
        sw, sh = cw, ch
    elif sw > sh * 1.2:
        # Landscape source going to 9:16: decode only a band around the face (1.7x the visible width),
        # not the whole wide frame. Same framing, a third of the pixels: 4K webcam cuts ran 9.5 min (26 Nov).
        bw = min(sw, int(sh * W / H * 1.7) // 2 * 2)
        bx = int(max(0, min(sw - bw, fx * sw - bw / 2))) // 2 * 2
        pre.append(f"crop={bw}:{sh}:{bx}:0")
        fx = (fx * sw - bx) / bw
        sw = bw
    s1 = max(W / sw, H / sh) * cut.get("zoom", lay["tight_zoom"] if cut["layout"] == "tight" else 1.0)
    tx1 = max(W - sw * s1, min(0.0, W / 2 - fx * sw * s1))
    ty1 = max(H - sh * s1, min(0.0, lay["face_at"] * H - fy * sh * s1))
    ax, ay = fx * sw, min(sh, (fy + fh * CHIN) * sh)
    acx, acy = ax * s1 + tx1, ay * s1 + ty1
    cut["_chin_y"] = acy
    # The push grows the head upward from the chin: cap it so the top of the head never leaves the frame
    # (webcam footage with little headroom hit the edge on energetic push-ins, 26 Nov).
    top_px = max(0.0, (fy - fh * 0.75) * sh)
    # Headroom: footage framed with the head at the top edge (webcams) may slide down up to 7% of the frame;
    # the strip above is filled by repeating the top rows of the shot (BORDER_REPLICATE), which only looks
    # right over a plain wall or sky, so it's allowed only when the top of the shot is plain.
    room_top = 0.0
    # repeating the top rows is safe while the top of the head (about 1.1 face heights above the face centre)
    # is clear of the top edge of the shot: walls, posts and sky extend cleanly, hair would streak
    if (fy - fh * 1.1) > 0.015:
        need = 0.06 * H - (ty1 + top_px * s1)
        room_top = max(0.0, min(0.07 * H, need))
        ty1 = ty1 + room_top
        acy = ay * s1 + ty1
        cut["_chin_y"] = acy
    s_cap = (acy - 0.03 * H) / max(1.0, ay - top_px)
    s_cap = max(s1, s_cap)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{cut['in']:.3f}", "-i", str(src), "-vf", ",".join(pre),
                            "-frames:v", str(frames), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(fps),
                            "-i", "-", *video_codec("16M"), "-pix_fmt", "yuv420p", str(vout)], stdin=subprocess.PIPE)
    size, dur, last = sw * sh * 3, frames / fps, None
    bw_a, bw_b = bw_window(cut, dur)
    for k in range(frames):
        buf = dec.stdout.read(size)
        if len(buf) == size:
            last = np.frombuffer(buf, np.uint8).reshape(sh, sw, 3)
        if last is None:
            sys.exit(f"no frames decoded from {src} at {cut['in']:.2f}s")
        s = min(s1 * zoom_at(k / fps, dur, cut, mo), s_cap)
        tx = max(W - sw * s, min(0.0, acx - ax * s))
        ty = max(H - sh * s, min(room_top, acy - ay * s))
        img = cv2.warpAffine(last, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if bw_a <= k / fps < bw_b:
            img = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        enc.stdin.write(img.tobytes())
    dec.stdout.close()
    dec.wait()
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit(f"motion encode failed for cut {cut.get('id')}")


def words_for(job, src, cache):
    stem = Path(src).stem
    if stem not in cache:
        for cand in (job / "transcript" / f"{stem}.json", job / "transcript" / "raw-whisperx" / f"{stem}.json"):
            if cand.exists():
                data = json.loads(cand.read_text())
                ws = data.get("word_segments") or [w for s in data["segments"] for w in s.get("words", [])]
                cache[stem] = ws
                break
        else:
            sys.exit(f"no transcript for {src} — run WhisperX first (see rough-cut skill)")
    return cache[stem]


def plan_joins(job, style, write=True):
    """Plan every join the way the QA gate will measure it, before anything renders.

    The air heard at a join is the quiet left at the END of the outgoing piece plus the quiet at the START of
    the incoming one: the cut throws away the middle of the gap. So both edges are measured from the gate's own
    silence line (the source's cutter threshold + 8 dB, in 20 ms frames), out-points that land inside a word are
    moved to finish it (or back out of the next one), in-points that land after a word's onset move back to the
    quiet before it, and then both sides grow into the real pause until the join has the gate's minimum + 0.04 s.
    Sentences said with less pause than that play as one continuous run. Overlapping cuts are fixed or refused.
    Asserted before rendering: a join that would fail the gate stops the job here, not four renders later."""
    raw = json.loads((job / "edit.json").read_text())
    cuts = raw.get("cuts", [])
    want = style["pacing"].get("min_join_gap_s", 0.12) + 0.04
    F = 0.02
    masks = {}

    def mask(src):
        if src not in masks:
            thr = quiet_frames(job / src)[1]
            masks[src] = quiet_frames(job / src, thr + 8)[0]   # the gate's line
        return masks[src]

    notes, problems = [], []
    for a, b in zip(cuts, cuts[1:]):
        same = a["src"] == b["src"]
        if same and b["in"] < a["out"] - 0.001:   # overlap: the same audio would play twice
            if a["out"] - b["in"] <= 0.15:
                notes.append(f"{a['id']}/{b['id']} overlapped {a['out'] - b['in']:.3f}s, fixed")
                a["out"] = b["in"]
            else:
                problems.append(f"{a['id']} ends at {a['out']:.3f}s after {b['id']} starts at {b['in']:.3f}s")
            continue
        if same and abs(b["in"] - a["out"]) < 0.002:
            continue   # one running sentence split for a punch-in: nothing is joined
        if same and b["in"] - a["out"] < 0.1:
            a["out"] = b["in"]
            notes.append(f"{a['id']}+{b['id']} played as one run")
            continue
        qa, qb = mask(a["src"]), mask(b["src"])
        ka = min(len(qa) - 1, max(0, round(a["out"] / F)))
        kb = min(len(qb) - 1, max(0, round(b["in"] / F)))
        if not qa[ka - 1 if ka else 0]:   # the out-point is inside sound
            v = 0
            while ka + v < len(qa) and not qa[ka + v] and v < 15:
                v += 1
            if v < 15 and (not same or ka + v < kb - 5):
                ka += v
                notes.append(f"{a['id']} finishes its last word")
            else:
                r = 0
                while ka - r - 1 > 0 and not qa[ka - r - 1] and r < 15:
                    r += 1
                if r < 15:
                    ka -= r
                    notes.append(f"{a['id']} backs out of the next word")
        if not qb[kb]:   # the in-point is after the onset
            r = 0
            while kb - r - 1 > 0 and not qb[kb - r - 1] and r < 15:
                r += 1
            if r < 15 and (not same or kb - r > ka + 5):
                kb -= r
                notes.append(f"{b['id']} starts before its first word")

        def tail(k):   # quiet frames just before frame k in qa
            n = 0
            while k - n - 1 >= 0 and qa[k - n - 1]:
                n += 1
            return n

        def head(k):   # quiet frames from frame k in qb
            n = 0
            while k + n < len(qb) and qb[k + n]:
                n += 1
            return n
        need = round(want / F)
        grew = False
        while tail(ka) + head(kb) < need:
            can_a = ka < len(qa) and qa[ka] and (not same or ka + 1 < kb)
            can_b = kb > 0 and qb[kb - 1] and (not same or kb - 1 > ka)
            if not can_a and not can_b:
                break
            if can_a and (not can_b or tail(ka) <= head(kb)):
                ka += 1
            else:
                kb -= 1
            grew = True
        air = (tail(ka) + head(kb)) * F
        if same and kb - ka <= 1:
            a["out"] = b["in"]   # the whole pause fits: play it as it was said
            notes.append(f"{a['id']}+{b['id']} keep their natural pause")
            continue
        if grew:
            notes.append(f"{a['id']}|{b['id']} air {air:.2f}s")
        a["out"], b["in"] = round(ka * F, 3), round(kb * F, 3)
        if air + 0.001 < want - 0.04:   # below the gate's own minimum: say so now
            if same:
                a["out"] = b["in"]
                notes.append(f"{a['id']}+{b['id']} pause too short to cut, kept whole")
            else:
                problems.append(f"{a['id']}->{b['id']}: only {air:.2f}s of quiet available (need {want - 0.04:.2f}s)")
    for a, b in zip(cuts, cuts[1:]):
        if a["src"] == b["src"] and b["in"] < a["out"] - 0.001:
            problems.append(f"overlap left between {a['id']} and {b['id']}")
        if a["out"] - a["in"] < 0.1:
            problems.append(f"{a['id']} is shorter than 0.1s after join planning")
    if problems:
        sys.exit("join planning stopped before rendering:\n  " + "\n  ".join(problems))
    if write:
        (job / "edit.json").write_text(json.dumps(raw, indent=1))
    if notes:
        print("joins planned: " + "; ".join(notes))
    return raw


def main():
    job = job_dir(sys.argv[1])
    _, style0 = load_edit(job)
    plan_joins(job, style0)
    edit, style = load_edit(job)
    fps = style["canvas"]["fps"]
    work = job / "outputs" / "segments"
    work.mkdir(parents=True, exist_ok=True)
    cycle, ci = style["layouts"]["cycle"], 0
    cache, t0, timeline_cuts, timeline_words, seg_v, seg_a = {}, 0.0, [], [], [], []
    claimed = set()
    cards = style["graphics"].get("hides_captions", [])

    # Faces first, for every cut, because where the faces sit decides where the text goes.
    for cut in edit["cuts"]:
        cut.setdefault("hflip", edit.get("hflip", False))
        if cut.get("layout", "fill") in ("fill", "tight") and "face" not in cut:
            # People nod and lean while they talk: sample the cut three times and frame for the
            # lowest the face gets, so a dipped chin still clears the caption line.
            span = cut["out"] - cut["in"]
            found = [f for f in (find_face(job / cut["src"], cut["in"] + span * k, cut.get("crop")) for k in (0.2, 0.5, 0.8)) if f]
            face = max(found, key=lambda f: f[1] + f[2] * CHIN) if found else None
            if face:
                cut["face"] = [round(1 - face[0], 3), face[1], face[2]] if cut["hflip"] and not cut.get("crop") else face
    # Captions go on the chest, under the face (Blake, 2026-10-07: easier to follow there, and it
    # leaves the top of the frame for graphics that add something new). `"band": "top"` in
    # edit.json is the escape hatch that puts captions above the head instead.
    # When the face is shot too low for that (selfie footage with a wall of headroom), every cut is
    # zoomed by one job-wide `lift` — just enough to raise the chin clear of the caption line.
    # Cuts under a big card go back to the full, un-zoomed frame and the card takes the headroom.
    W, H, lay, cap = style["canvas"]["w"], style["canvas"]["h"], style["layouts"], style["captions"]
    band, lift, chin_at, heads, chins = edit.get("band", "bottom"), 1.0, None, [], []
    faced = sorted((c for c in edit["cuts"] if len(c.get("face") or []) > 2), key=lambda c: c["face"][1])
    motion = style.get("motion")
    if band == "bottom" and faced and not motion:  # a motion style anchors on the chin instead
        mid = faced[len(faced) // 2]
        msw, msh, _ = video_dims(job / mid["src"])
        SH0 = msh * max(W / msw, H / msh)
        chin_src = mid["face"][1] + mid["face"][2] * CHIN
        if mid["face"][1] * SH0 - lay["face_at"] * H > SH0 - H:  # cropping alone can't lift it
            limit = cap["y_center"] - cap["size"] * 0.55 - lay["chin_clearance"]
            lift = min(lay["max_lift_zoom"], max(1.0, (H - limit) / (SH0 * (1 - chin_src))))
            chin_at = chin_src * lift * SH0 - (lift * SH0 - H)
    card_band = "top" if lift > 1.05 else band
    if motion and band == "bottom" and faced and motion.get("max_lift", 1.0) > 1.0:
        # Footage shot with the face low in frame (a landscape clip cropped to 9:16): one job-wide zoom,
        # just enough that the lowest chin clears the caption line inside Instagram's safe box
        # (plenty-of-work-booked-out, 11 Nov: captions sat on her chin). Capped: past that, flag it.
        limit = cap["y_max"] - cap["size"] * 0.55 - lay["chin_clearance"]

        def chin_px(c, L):
            csw, csh, _ = video_dims(job / c["src"])
            if c.get("crop"):
                csw, csh = c["crop"][0], c["crop"][1]
            s_ = max(W / csw, H / csh) * (lay["tight_zoom"] if c.get("layout") == "tight" else 1.0) * L
            ty_ = max(H - csh * s_, min(0.0, lay["face_at"] * H - c["face"][1] * csh * s_))
            return min(csh, (c["face"][1] + c["face"][2] * CHIN) * csh) * s_ + ty_
        L = 1.0
        while L < motion["max_lift"] and max(chin_px(c, L) for c in faced) > limit:
            L = round(L + 0.02, 2)
        if L > 1.0:
            lift = L
            for c in faced:
                c.setdefault("zoom", round(L * (lay["tight_zoom"] if c.get("layout") == "tight" else 1.0), 3))
            print(f"faces sit low in this footage: every shot zoomed x{L:.2f} so captions clear the chin"
                  + ("" if max(chin_px(c, L) for c in faced) <= limit else " (still not clear at the cap: check the sheet)"))
    if motion:
        hero = {h.lower() for h in edit.get("captions", {}).get("hero", [])}
        if motion.get("auto_push", True):
            n_push = plan_pushes(edit["cuts"], lambda c: words_for(job, c["src"], cache), motion, hero)
            print(f"{n_push} push-ins planned")
        # Where the picture comes back from a full-screen card, the shot settles in again.
        ends = [g["at"] + g["dur"] for g in edit.get("graphics", []) if g["kind"] in style["graphics"].get("takeovers", [])]
        tt = 0.0
        for k, cut in enumerate(edit["cuts"]):
            d = max(1, round((cut["out"] - cut["in"]) * fps)) / fps
            cut["_settles"] = sorted({round(e - tt, 3) for e in ends if tt - 0.05 <= e < tt + d - 0.2})
            cut["_settles"] = [max(0.0, x) for x in cut["_settles"]]
            if k > 0 and not motion.get("settle_every_cut"):
                cut["_first"] = False
            tt += d

    for i, cut in enumerate(edit["cuts"]):
        src = job / cut["src"]
        sw, sh, _ = video_dims(src)
        if "layout" not in cut:
            cut["layout"] = cycle[ci % len(cycle)]
            ci += 1
        frames = max(1, round((cut["out"] - cut["in"]) * fps))
        dur = frames / fps  # frame-exact so picture and audio stay aligned across the concat
        under_card = any(g["kind"] in cards and g["at"] < t0 + dur - 0.1 and g["at"] + g["dur"] > t0 + 0.1 for g in edit.get("graphics", []))
        if cut["layout"] in ("fill", "tight"):
            if under_card and not motion:
                cut["layout"] = "fill"  # no punch-in under a card: the smaller face leaves it room
            if lift > 1.05 and cut.get("face") and "zoom" not in cut:
                if under_card:
                    cut["zoom"], cut["face_at"] = 1.0, min(0.62, cut["face"][1])
                else:
                    cut["zoom"] = round(lift * (lay["lift_punch"] if cut["layout"] == "tight" else 1.0), 3)
                    cut["_pin_chin"] = chin_at
            elif band == "top" and cut.get("face"):
                cut.setdefault("face_at", min(0.62, cut["face"][1]))  # leave the face where it was shot
                cut["_pin_head"] = True
            elif under_card:
                cut.setdefault("face_at", style["layouts"]["face_at_under_card"])
        vout, aout = work / f"{i:03d}.mp4", work / f"{i:03d}.wav"
        if motion and cut["layout"] in ("fill", "tight"):
            render_motion(src, cut, style, sw, sh, frames, vout)
            chins.append(cut.pop("_chin_y"))
        else:
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{cut['in']:.3f}", "-t", f"{dur + 0.5:.3f}", "-i", str(src),
                 "-filter_complex", video_filter(cut, style, sw, sh), "-map", "[v]", "-frames:v", str(frames),
                 "-an", *video_codec("16M"), "-r", str(fps), str(vout)])
        fade_out = max(0.0, dur - 0.012)
        # A punch-in split inside one sentence (storyboard.py) is the same audio running on: no fade
        # at that join, or the voice dips for 20ms mid-word (Blake's 'voice cuts out' note).
        cuts_ = edit["cuts"]
        joined_prev = i > 0 and cuts_[i - 1]["src"] == cut["src"] and abs(cuts_[i - 1]["out"] - cut["in"]) < 0.002
        joined_next = i + 1 < len(cuts_) and cuts_[i + 1]["src"] == cut["src"] and abs(cuts_[i + 1]["in"] - cut["out"]) < 0.002
        fades = ([] if joined_prev else ["afade=t=in:st=0:d=0.008"]) + ([] if joined_next else [f"afade=t=out:st={fade_out:.4f}:d=0.012"])
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{cut['in']:.3f}", "-t", f"{dur:.4f}", "-i", str(src), "-vn",
             "-ac", "2", "-ar", "48000", "-af",
             ",".join(fades + [f"apad=whole_dur={dur:.4f}"]),
             "-c:a", "pcm_s16le", str(aout)])
        cut.pop("_pin_head", None)
        cut.pop("_pin_chin", None)
        if cut.get("_head"):
            heads.append(cut.pop("_head"))
        got = duration(must_exist(vout))
        if abs(got - dur) > 1.5 / fps:
            sys.exit(f"segment {i} duration {got:.3f}s != expected {dur:.3f}s — frame timing bug, do not paper over")
        must_exist(aout)

        kept = []
        for w in words_for(job, cut["src"], cache):
            if "start" not in w or "end" not in w:
                continue
            # keyed on where the word starts: WhisperX stretches a phrase-final word's end across
            # the following pause, so a midpoint test drops the last word of a tightly cut line
            # ...and a first word whose start sits just before the snapped in-point but whose sound is
            # inside the cut still gets its caption (draft_16: 'you', 'Then', 'Now,' were heard, not shown)
            early = w["start"] < cut["in"] - 0.03 and w["end"] > cut["in"] + 0.1 and cut["in"] - w["start"] < 0.45 \
                and (cut["src"], w["start"]) not in claimed
            if cut["in"] - 0.03 <= w["start"] < cut["out"] - 0.08 or early:
                claimed.add((cut["src"], w["start"]))
                kept.append({"w": w["word"].strip(), "start": round(max(0.0, w["start"] - cut["in"]) + t0, 3),
                             "end": round(min(dur, w["end"] - cut["in"]) + t0, 3)})
        timeline_words += kept
        timeline_cuts.append({"id": cut.get("id", f"c{i + 1}"), "start": round(t0, 3), "end": round(t0 + dur, 3),
                              "layout": cut["layout"], "src": cut["src"], "face": cut.get("face"),
                              "pushes": [round(t0 + p0, 3) for p0, _, _ in cut.pop("_pushes", [])],
                              "bw_s": round(bw_window(cut, dur)[1] - bw_window(cut, dur)[0], 3),
                              "bw_at": round(t0 + bw_window(cut, dur)[0], 3) if cut.get("bw") else None,
                              "text": cut.get("text") or " ".join(k["w"] for k in kept)})
        seg_v.append(vout)
        seg_a.append(aout)
        t0 += dur

    lst = work / "concat.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in seg_v))
    base = job / "outputs" / "base.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-an", str(base)])
    speech = job / "outputs" / "speech.wav"
    ins = [x for p in seg_a for x in ("-i", str(p))]
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex",
         "".join(f"[{k}:a]" for k in range(len(seg_a))) + f"concat=n={len(seg_a)}:v=0:a=1[a]",
         "-map", "[a]", "-c:a", "pcm_s16le", str(speech)])
    bd, sd = duration(must_exist(base)), duration(must_exist(speech))
    if abs(bd - t0) > 0.1 or abs(sd - t0) > 0.1:
        sys.exit(f"assembled lengths drifted: plan {t0:.3f}s base {bd:.3f}s speech {sd:.3f}s")

    cap = style["captions"]
    caption_y = cap["y_center"]
    if chin_at is not None:  # lift was capped: keep the zoom gentle and lower the captions instead
        caption_y = int(min(cap["y_max"], max(caption_y, chin_at + lay["chin_clearance"] + cap["size"] * 0.55)))
    if chins:  # every cut keeps its chin where it was framed, so one line clears all of them
        caption_y = int(min(cap["y_max"], max(caption_y, max(chins) + lay["chin_clearance"] + cap["size"] * 0.55)))
    if band == "top" and heads:
        caption_y = max(style["safe"]["top"] + 330, min(h[0] for h in heads) - int(cap["size"] * 0.6))
    (job / "transcript").mkdir(exist_ok=True)
    (job / "transcript" / "timeline.json").write_text(
        json.dumps({"duration": round(t0, 3), "band": band, "card_band": card_band, "lift": round(lift, 3), "caption_y": caption_y, "cuts": timeline_cuts,
                    "words": timeline_words}, indent=1))
    print(f"base {bd:.2f}s · {len(seg_v)} cuts · {len(timeline_words)} words · captions {band} at y={caption_y}, cards {card_band}, lift x{lift:.2f}")
    for c in timeline_cuts:
        print(f"  {c['start']:6.2f}–{c['end']:6.2f}  {c['layout']:<8} {c['text']}")


if __name__ == "__main__":
    main()
