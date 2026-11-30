#!/usr/bin/env python3
"""Short-form caption track — one transparent overlay clip for the whole edit.

Usage: python3 scripts/reel_captions.py <job>

Reads   transcript/timeline.json (from reel_cut.py), edit.json (hero words, per-graphic
        hide_captions windows), the active style's captions block, brand.md mishear list.
Writes  graphics-build/captions.mov    alpha clip, canvas width x strip height
        graphics-build/captions.json   every unit's time window and pixel box (the QA gate
                                       measures safe zones and face overlap from this)

Words pop on one at a time on the frame they're spoken and hold until the unit ends. Units are
at most style.captions.max_words words; every unit is shrunk to fit inside the side margins, so
a caption can never touch the frame edge.

style.captions.pop = {"from": 0.7, "peak": 1.1, "s": 0.2} is the word-pop look (2026-11-11): each word
lands on its own spoken start and springs from -> peak -> 1.0 while it fades in over two frames.
style.captions.hero_max caps the green keywords per unit (a number first, then the job's hero words),
so one word carries each phrase instead of a green line.
"""
import json
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from reel_common import ROOT, display_font, job_dir, load_edit, must_exist


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mishears():
    pairs = {}
    for line in (ROOT / "brand.md").read_text().split("## Mishear list")[-1].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and cells[0] not in ("Heard", "") and not set(cells[0]) <= set("-"):
            if " " not in cells[0] and " " not in cells[1]:  # single-word swaps only
                pairs[cells[0].lower()] = cells[1]
    return pairs


def is_hero(word, hero):
    bare = re.sub(r"[^a-z0-9%$]", "", word.lower())
    return bool(re.search(r"\d|%|\$", bare)) or bare in hero


def apply_fixes(words, fixes):
    """edit.json captions.fix: {"heard words": "said words"} — phrase-level, so a mis-heard
    'staking off' can become 'attacking'. Replacement words share the original words' time span."""
    norm = lambda s: re.sub(r"[^a-z0-9%$']", "", s.lower())
    out, i = [], 0
    rules = sorted(((k.split(), v.split()) for k, v in fixes.items()), key=lambda r: -len(r[0]))
    while i < len(words):
        for heard, said in rules:
            seg = words[i:i + len(heard)]
            if len(seg) == len(heard) and [norm(w["w"]) for w in seg] == [norm(h) for h in heard]:
                tail = re.search(r"[.!?,;:]+$", seg[-1]["w"])
                t0, t1 = seg[0]["start"], seg[-1]["end"]
                for k, sw in enumerate(said):
                    keep_tail = tail and k == len(said) - 1 and not re.search(r"[.!?,;:]$", sw)  # 'no-brainer.' already has one
                    out.append({"w": sw + (tail.group(0) if keep_tail else ""),
                                "start": round(t0 + (t1 - t0) * k / len(said), 3),
                                "end": round(t0 + (t1 - t0) * (k + 1) / len(said), 3)})
                i += len(heard)
                break
        else:
            out.append(words[i])
            i += 1
    return out


def build_units(words, cap, hidden, hero, total, cut_starts, fits=None):
    units, cur = [], []

    def flush():
        if cur:
            units.append(list(cur))
            cur.clear()

    for i, w in enumerate(words):
        if any(a <= w["start"] < b for a, b in hidden):
            flush()
            continue
        if cur:
            gap = w["start"] - cur[-1]["end"]
            chars = sum(len(x["w"]) for x in cur) + len(cur) + len(w["w"])
            crosses_cut = any(cur[-1]["start"] < c <= w["start"] + 0.02 for c in cut_starts)  # never carry a caption over a cut
            too_wide = fits is not None and not fits(cur + [w])  # fixed-size captions split, never shrink
            if crosses_cut or gap > cap["gap_break_s"] or len(cur) >= cap["max_words"] or chars > cap["max_chars"] or too_wide:
                flush()
        cur.append(w)
        if re.search(r"[.!?,;:]$", w["w"]):
            flush()
    flush()
    # A lone little word ('a', 'to', 'hey,') flashing by itself reads as a stutter: it joins the unit
    # before it when they run on and it fits, else the one after.
    k = 0
    while cap.get("merge_orphans") and k < len(units):
        u = units[k]
        if len(u) == 1 and len(re.sub(r"\W", "", u[0]["w"])) <= 4 and not re.search(r"[.!?]$", u[0]["w"]):
            cross = lambda a, b: any(a["start"] < c <= b["start"] + 0.02 for c in cut_starts)
            hid = lambda a, b: any(a["start"] <= h0 <= b["start"] for h0, _ in hidden)
            if k and u[0]["start"] - units[k - 1][-1]["end"] <= cap["gap_break_s"] and not cross(units[k - 1][-1], u[0]) \
                    and not hid(units[k - 1][-1], u[0]) and not re.search(r"[.!?,;:]$", units[k - 1][-1]["w"]) \
                    and len(units[k - 1]) <= cap["max_words"] and (fits is None or fits(units[k - 1] + u)):
                units[k - 1] += u
                del units[k]
                continue
            if k + 1 < len(units) and units[k + 1][0]["start"] - u[0]["end"] <= cap["gap_break_s"] and not cross(u[0], units[k + 1][0]) \
                    and not hid(u[0], units[k + 1][0]) and len(units[k + 1]) <= cap["max_words"] and (fits is None or fits(u + units[k + 1])):
                units[k + 1][:0] = u
                del units[k]
                continue
        k += 1
    out = []
    lead = cap.get("lead_s", 0.0)
    whole_prev = cap.get("whole_chunk", False)
    for k, u in enumerate(units):
        nxt = units[k + 1][0]["start"] if k + 1 < len(units) else total
        end = min(nxt, u[-1]["end"] + cap["linger_s"])
        if "clear_gap_s" in cap:  # the refs: a chunk holds until the next one swaps in; only a real
            # pause (>= clear_gap_s) clears the screen, hold_s after the last word ends
            end = nxt - lead if nxt - u[-1]["end"] < cap["clear_gap_s"] else min(nxt - lead, u[-1]["end"] + cap["hold_s"])
        for a in [h[0] for h in hidden] + cut_starts:
            if u[-1]["start"] < a < end:
                end = a
        t0 = max(0.0, u[0]["start"] - lead)
        if end - t0 < 0.15:  # too quick to read (a word squeezed against the next): it joins the
            if k + 1 < len(units) and not any(t0 <= a < units[k + 1][0]["start"] for a in [h[0] for h in hidden] + cut_starts) \
                    and (fits is None or fits(u + units[k + 1])):  # never wider than the safe box (draft_24: 'them, hey it's a')
                units[k + 1][:0] = u  # next chunk rather than vanish — v4 lost 'a $25K' this way
                continue
            if out and out[-1]["t1"] >= t0 - 0.05:
                out[-1]["words"] += [{"w": x["w"], "t": out[-1]["t0"] if whole_prev else x["start"], "hero": is_hero(x["w"], hero)} for x in u]
                out[-1]["t1"] = round(max(out[-1]["t1"], end), 3)
                continue
        whole = cap.get("whole_chunk", False)  # hard swap: every word of a chunk lands together
        out.append({"t0": round(t0, 3), "t1": round(end, 3),
                    "words": [{"w": x["w"], "t": t0 if whole else max(t0, x["start"] - lead), "hero": is_hero(x["w"], hero)} for x in u]})
    return out


def ease_out_back(p):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def spring(p, lo, peak):
    """lo -> peak in the first 55% (ease-out), then settle to 1.0 (ease-in-out)."""
    if p >= 1:
        return 1.0
    if p < 0.55:
        q = p / 0.55
        return lo + (peak - lo) * (1 - (1 - q) ** 3)
    q = (p - 0.55) / 0.45
    return peak + (1.0 - peak) * (3 * q * q - 2 * q ** 3)


def one_hero(unit, hero_max):
    """Keep at most hero_max green words in a unit: numbers/money first, then the last hero word."""
    hs = [w for w in unit["words"] if w["hero"]]
    if hero_max is None or len(hs) <= hero_max:
        return
    hs.sort(key=lambda w: (not re.search(r"\d", w["w"]), -unit["words"].index(w)))
    for w in hs[hero_max:]:
        w["hero"] = False


def main():
    job = job_dir(sys.argv[1])
    edit, style = load_edit(job)
    cap, W, H, fps = style["captions"], style["canvas"]["w"], style["canvas"]["h"], style["canvas"]["fps"]
    tl = json.loads((job / "transcript" / "timeline.json").read_text())
    fix = mishears()
    words = [dict(w, w=fix.get(w["w"].lower().strip(".,!?"), w["w"])) for w in tl["words"]]
    words = apply_fixes(words, edit.get("captions", {}).get("fix", {}))
    hero = {h.lower() for h in edit.get("captions", {}).get("hero", [])}
    # Big cards take the caption band for their window; captions step aside rather than stack.
    hides = style["graphics"].get("hides_captions", [])
    hidden = [(g["at"], g["at"] + g["dur"]) for g in edit.get("graphics", []) if g.get("hide_captions", g["kind"] in hides)]
    max_w = W - 2 * cap["side_margin"]
    ig = style.get("ig_safe")
    if ig:  # captions are centred on the frame, and Instagram's button column makes the right side the tight one
        # the gate measures a caption at its pop overshoot, with its stroke and shadow pad
        peak = (cap.get("pop") or {}).get("peak", 1.0)
        max_w = min(max_w, (2 * min(ig["x1"] - W / 2, W / 2 - ig["x0"]) - 40) / peak)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    font_path, font_index = display_font(style)
    case = (lambda t: t.upper()) if cap["uppercase"] else (lambda t: t)
    fits = None
    if cap.get("fixed_size"):
        f0 = ImageFont.truetype(font_path, cap["size"], index=font_index)
        g0 = round(cap["size"] * cap["word_gap_frac"])
        fits = lambda ws: sum((lambda b: b[2] - b[0])(probe.textbbox((0, 0), case(x["w"]), font=f0, stroke_width=cap["stroke_px"])) for x in ws) + g0 * (len(ws) - 1) <= max_w - 12
    units = build_units(words, cap, hidden, hero, tl["duration"], [c["start"] for c in tl["cuts"]], fits)
    for u in units:
        one_hero(u, cap.get("hero_max"))
    pop = cap.get("pop")

    ink, stroke = hexrgb(style["colours"]["ink"]), hexrgb(style["colours"]["bg"])
    accent = hexrgb(style["colours"].get("hero", style["colours"]["accent"]))
    strip_h = int(cap["size"] * 2.6)
    strip_y = int(tl.get("caption_y", cap["y_center"]) - strip_h / 2)

    for u in units:
        size = cap["size"]
        while True:
            font = ImageFont.truetype(font_path, size, index=font_index)
            sw = max(2, round(cap["stroke_px"] * size / cap["size"]))
            gap = round(size * cap["word_gap_frac"])
            texts = [case(w["w"]) for w in u["words"]]
            boxes = [probe.textbbox((0, 0), t, font=font, stroke_width=sw) for t in texts]
            widths = [b[2] - b[0] for b in boxes]
            total = sum(widths) + gap * (len(texts) - 1)
            if total <= max_w or size <= cap["min_size"]:
                break
            size -= 4
        asc = probe.textbbox((0, 0), "HXg", font=font, stroke_width=sw)
        th = asc[3] - asc[1]
        pad = sw + 14 + max(0, cap.get("shadow_blur", 7) - 7) * 2
        x = (W - total) / 2
        u["size"], u["sprites"] = size, []
        for t, b, wd, w in zip(texts, boxes, widths, u["words"]):
            img = Image.new("RGBA", (wd + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
            shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
            sa = cap.get("shadow_alpha", 150)
            ImageDraw.Draw(shadow).text((pad - b[0], pad - asc[1] + 6), t, font=font, fill=(0, 0, 0, sa),
                                        stroke_width=sw, stroke_fill=(0, 0, 0, sa))
            img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(cap.get("shadow_blur", 7))))
            ImageDraw.Draw(img).text((pad - b[0], pad - asc[1]), t, font=font, fill=(accent if w["hero"] else ink) + (255,),
                                     stroke_width=sw, stroke_fill=stroke + (255,))
            u["sprites"].append((img, int(x - pad), int(strip_h / 2 - th / 2 - pad), w["t"]))
            x += wd + gap
        u["bbox"] = [int((W - total) / 2), int(strip_y + strip_h / 2 - th / 2), int((W + total) / 2), int(strip_y + strip_h / 2 + th / 2)]

    out = job / "graphics-build" / "captions.mov"
    out.parent.mkdir(exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{strip_h}",
                           "-r", str(fps), "-i", "-", "-c:v", "qtrle", str(out)], stdin=subprocess.PIPE)
    blank = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
    blank_bytes = blank.tobytes()
    n, ui = round(tl["duration"] * fps), 0
    for f in range(n):
        t = f / fps
        while ui < len(units) and t >= units[ui]["t1"]:
            ui += 1
        if ui >= len(units) or t < units[ui]["t0"] - 1e-6:
            ff.stdin.write(blank_bytes)
            continue
        frame = blank.copy()
        for img, sx, sy, wt in units[ui]["sprites"]:
            age = t - wt
            if age < -1e-6:
                continue
            if pop:
                sc = spring(min(1.0, age / pop["s"]), pop["from"], pop["peak"])
            else:
                p = min(1.0, age / cap["pop_s"]) if cap["pop_s"] > 0 else 1.0
                sc = 0.78 + 0.22 * ease_out_back(p)
            if abs(sc - 1.0) > 0.004:
                nw, nh = max(2, round(img.width * sc)), max(2, round(img.height * sc))
                im = img.resize((nw, nh), Image.LANCZOS)
                if pop and age < 2 / fps - 1e-6:  # fades in over the first two frames, so the pop reads as a land, not a flash
                    im.putalpha(im.getchannel("A").point(lambda a, k=0.45 + 0.55 * age * fps / 2: int(a * k)))
                ox, oy = sx + (img.width - nw) // 2, sy + (img.height - nh) // 2
                frame.alpha_composite(im.crop((max(0, -ox), max(0, -oy), min(nw, W - ox), min(nh, strip_h - oy))), (max(0, ox), max(0, oy)))
            else:
                frame.alpha_composite(img, (sx, max(0, sy)))
        ff.stdin.write(frame.tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("caption encode failed")
    must_exist(out)
    manifest = {"strip_y": strip_y, "strip_h": strip_h, "units": [
        {"t0": u["t0"], "t1": u["t1"], "text": " ".join(w["w"] for w in u["words"]), "size": u["size"], "bbox": u["bbox"],
         "words": [{"w": w["w"], "t": round(w["t"], 3), "hero": w["hero"]} for w in u["words"]]}
        for u in units]}
    (job / "graphics-build" / "captions.json").write_text(json.dumps(manifest, indent=1))
    small = [u for u in units if u["size"] <= cap["min_size"]]
    print(f"{len(units)} caption units · strip y={strip_y} h={strip_h} · {len(small)} at minimum size")
    for u in units:
        print(f"  {u['t0']:6.2f}–{u['t1']:6.2f}  {u['size']:>3}px  {' '.join(('*' + w['w'] + '*') if w['hero'] else w['w'] for w in u['words'])}")


if __name__ == "__main__":
    main()
