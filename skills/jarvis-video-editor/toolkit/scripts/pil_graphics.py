#!/usr/bin/env python3
"""Fallback renderer for the kinetic-ai kinds (step, counter, follow) when HyperFrames can't run.

Usage: python3 scripts/pil_graphics.py <job>

Same contract as reel_graphics.py: one transparent graphics-build/<id>.mov per graphic, length
dur + tail_margin. Added 2026-10-23 (J-92): the editor's sandbox can't launch Chromium, so the
HyperFrames step/follow templates can't render here. Drawn with PIL frame by frame, eased with
the same curves (power3.out entrances, word-by-word write-on).
"""
import json
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from reel_common import job_dir, load_edit, pil_font

HN, GEO = "/System/Library/Fonts/HelveticaNeue.ttc", "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
BG, GREY, WHITE = (13, 15, 18, 255), (138, 143, 150, 255), (255, 255, 255, 255)


def font(size, serif=False):
    return pil_font("serif-italic", size, GEO) if serif else pil_font("ui-bold", size, HN, 1)


def ease(p):  # power3.out
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def hexrgba(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def step(g, t, W, H, acc, pip):
    k = min(1.0, t / max(0.5, g["dur"]))  # the page warms slightly over its life: never a frozen frame
    im = Image.new("RGBA", (W, H), (13 + int(9 * k), 15 + int(9 * k), 18 + int(11 * k), 255))
    d = ImageDraw.Draw(im)
    bx, by, bw, bh = pip["box"]
    # the face-cam window: punched out, reel_assemble's pip pass drops the speaker in here
    mask = Image.new("L", (W, H), 255)
    ImageDraw.Draw(mask).rounded_rectangle([bx, by, bx + bw, by + bh], pip["radius"], fill=0)
    im.putalpha(mask)
    d = ImageDraw.Draw(im)
    tabs, tab = g["params"].get("tabs", []), g["params"].get("tab", -1)
    f = font(28)
    x = 90
    for i, name in enumerate(tabs):
        on = i <= tab
        d.ellipse([x, 168, x + 14, 182], fill=acc if on else (58, 61, 66, 255))
        d.text((x + 24, 160), name, font=f, fill=WHITE if on else (93, 97, 104, 255))
        x += 40 + d.textlength(name, font=f) + 30
    # a panel up top holding the label as a big statement (the 'UI card' of the reference)
    d.rounded_rectangle([60, 260, W - 60, 900], 34, fill=(22, 25, 30, 255), outline=(40, 44, 50, 255), width=2)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([100 + i * 34, 300, 120 + i * 34, 320], fill=c + (255,))
    words = g["params"]["label"].split()
    fl, y, line, lines = font(78), 0, [], []
    for w in words:  # wrap into the panel
        if line and d.textlength(" ".join(line + [w]), font=fl) > W - 220:
            lines.append(line)
            line = []
        line.append(w)
    lines.append(line)
    k = 0
    for li, ln in enumerate(lines):
        xx = 110
        for w in ln:
            at = 0.35 + k * 0.2
            if t >= at:
                hl = any(ch.isdigit() for ch in w) or "$" in w
                d.text((xx, 400 + li * 100), w, font=fl, fill=acc if hl else WHITE)
            xx += d.textlength(w + " ", font=fl)
            k += 1
    # a thin accent bar snaps full in ~1s (Blake 23 Oct: filling across the card's whole life "takes way
    # too long"); the warming page keeps it from reading as a frozen frame
    d.rounded_rectangle([110, 850, W - 110, 858], 4, fill=(40, 44, 50, 255))
    d.rounded_rectangle([110, 850, 110 + (W - 220) * ease(min(1.0, max(0.0, t - 0.2) / 0.9)), 858], 4, fill=acc)
    p = ease(t / 0.25)
    num = f"{g['params']['n']:02d}"
    fn = font(300)
    d.text((bx + bw + 40, by - 30 + 40 * (1 - p)), num, font=fn, fill=acc[:3] + (int(255 * p),))
    d.text((bx + bw + 48, by - 60), "STEP", font=font(28), fill=GREY)
    return im


def counter(g, t, W, H, acc, pip):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    txt = g["params"]["text"]
    import re
    m = re.search(r"[\d,.]+", txt)
    target = float(m.group(0).replace(",", ""))
    v = target * ease(t / min(0.8, g["dur"] * 0.5))
    shown = txt.replace(m.group(0), f"{int(round(v)):,}" if "," in m.group(0) or v >= 1000 else f"{int(round(v))}")
    f = font(190)
    w = d.textlength(shown, font=f)
    lead = g["params"].get("lead", "")
    fl = font(54, serif=True)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.text(((W - w) / 2, 290 + 6), shown, font=f, fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.text(((W - d.textlength(lead, font=fl)) / 2, 230), lead, font=fl, fill=WHITE)
    d.text(((W - w) / 2, 290), shown, font=f, fill=acc)
    bw = 520
    d.rounded_rectangle([(W - bw) / 2, 520, (W + bw) / 2, 532], 6, fill=(255, 255, 255, 90))
    d.rounded_rectangle([(W - bw) / 2, 520, (W - bw) / 2 + bw * ease(t / 0.8), 532], 6, fill=acc)
    sub = g["params"].get("sub", "")
    fs = font(40)
    d.text(((W - d.textlength(sub, font=fs)) / 2, 552), sub, font=fs, fill=WHITE)
    return im


def follow(g, t, W, H, acc, pip):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = ease(t / 0.3)
    y0 = 1240 + 60 * (1 - p)  # below the face (gate: graphics never cover it)
    a = int(235 * p)
    d.rounded_rectangle([90, y0, W - 90, y0 + 330], 30, fill=(20, 22, 26, a))
    d.ellipse([130, y0 + 40, 240, y0 + 150], fill=acc[:3] + (a,))
    d.text((270, y0 + 50), g["params"]["handle"], font=font(46), fill=(255, 255, 255, a))
    d.text((270, y0 + 108), g["params"].get("bio", ""), font=font(28), fill=(154, 160, 166, a))
    press = min(1.0, g["dur"] * 0.45)
    done = t >= press + 0.08
    sc = 0.94 if press <= t < press + 0.08 else 1.0
    bx0, bx1 = 130 + (1 - sc) * 400, W - 130 - (1 - sc) * 400
    by0, by1 = y0 + 190, y0 + 280
    if done:
        d.rounded_rectangle([bx0, by0, bx1, by1], 20, outline=(255, 255, 255, a), width=3)
        lab, col = "Following ✓", (255, 255, 255, a)
    else:
        d.rounded_rectangle([bx0, by0, bx1, by1], 20, fill=acc[:3] + (a,))
        lab, col = "Follow", (13, 15, 18, a)
    f = font(42)
    lab = lab.replace(" ✓", "")  # Helvetica has no ✓ glyph (rendered a box): draw the tick as lines
    tw = d.textlength(lab, font=f) + (56 if done else 0)
    x0 = (W - tw) / 2
    d.text((x0, by0 + 22), lab, font=f, fill=col)
    if done:
        cx, cy = x0 + tw - 34, by0 + 45
        d.line([(cx, cy), (cx + 11, cy + 12), (cx + 30, cy - 12)], fill=col, width=6, joint="curve")
    return im


def shot(g, t, W, H, acc, pip):
    """premium style: a real screenshot he mentions pops in above his head — scale 0.94->1 and fade
    over in_s, fade out over out_s, rounded corners and a soft shadow. No text, no frame, no label:
    the screenshot is the graphic (Blake 2026-11-10: natural pop-ups, not presentation banners)."""
    cfg = g["_cfg"]
    if "_card" not in g:
        img = Image.open(g["_job"] / g["params"]["image"]).convert("RGBA")
        bw = cfg["box_w"]
        img = img.resize((bw, round(img.height * bw / img.width)), Image.LANCZOS)
        img = img.crop((0, 0, bw, min(img.height, cfg.get("max_h", 900))))
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), cfg["radius"], fill=255)
        img.putalpha(mask)
        pad = 40
        card = Image.new("RGBA", (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
        sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10, pad + img.width, pad + img.height + 10), cfg["radius"], fill=(0, 0, 0, 120))
        card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(18)))
        card.alpha_composite(img, (pad, pad))
        g["_card"] = card
    card = g["_card"]
    k_in = ease(t / cfg["in_s"])
    k_out = max(0.0, min(1.0, (g["dur"] - t) / cfg["out_s"]))
    a, sc = min(k_in, k_out), 0.94 + 0.06 * k_in
    c = card.resize((max(1, round(card.width * sc)), max(1, round(card.height * sc))), Image.BILINEAR)
    if a < 1:
        c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame.alpha_composite(c, ((W - c.width) // 2, cfg["y_top"] - 40 + round((card.height - c.height) / 2)))
    return frame


# ---- premium v3 (2026-11-11): a few animated visuals that show the line being said.
# Blake on IMG_1407 draft 26: "looks good... i would definitely include some more visuals", with a reference set's
# Meta ads as the reference ("super simple, but has a few animations"): a big green number over the
# speaker, a small-number -> big-number comparison and a proof object over a dimmed, blurred speaker.
AVN = "/System/Library/Fonts/Avenir Next.ttc"


def heavy(size, index=8):
    return pil_font("display", size, AVN, index)


def spring(t, s=0.2, lo=0.7, peak=1.1):
    """The caption pop: lo -> peak -> 1 over s seconds."""
    if t <= 0:
        return lo
    p = min(1.0, t / s)
    return lo + (peak - lo) * (p / 0.6) if p < 0.6 else peak + (1 - peak) * ((p - 0.6) / 0.4)


def fade(g, t, cfg):
    return max(0.0, min(1.0, t / cfg.get("in_s", 0.12), (g["dur"] - t) / cfg.get("out_s", 0.12)))


def counted(text, k):
    """'$300,000' at k (0-1) of its count-up; text with no digits (or k=1) comes back as written."""
    import re
    m = re.search(r"\d[\d,]*", text)
    if not m or k >= 1:
        return text
    v = int(m.group(0).replace(",", "")) * ease(k)
    return text.replace(m.group(0), f"{int(round(v)):,}" if "," in m.group(0) else str(int(round(v))))


def stamp(text, f, fill, glow=None, stroke=8):
    """Text on its own tight layer: dark stroke, soft drop shadow and (for the green numbers) a glow."""
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    x0, y0, x1, y1 = d0.textbbox((0, 0), text, font=f, stroke_width=stroke)
    pad = 60
    im = Image.new("RGBA", (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - x0, pad - y0 + 8), text, font=f, fill=(0, 0, 0, 210), stroke_width=stroke, stroke_fill=(0, 0, 0, 210))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    if glow:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).text((pad - x0, pad - y0), text, font=f, fill=glow[:3] + (150,))
        im = Image.alpha_composite(im, gl.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(12, 14, 18, 255))
    return im


def place(frame, layer, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.BILINEAR)
    if alpha < 1:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(layer, (round(cx - layer.width / 2), round(cy - layer.height / 2)))


def scrim(W, H, a, cfg):
    return Image.new("RGBA", (W, H), (8, 10, 14, int(255 * cfg.get("scrim", 0.62) * a)))


def bignum(g, t, W, H, acc, pip):
    """One big green number landing above his head as he says it ("10x", "$300,000"), with an optional small
    white tag under it. No box, no scrim: the number is the graphic. params: text, tag?, count?"""
    cfg, P = g["_cfg"], g["params"]
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = min(1.0, (g["dur"] - t) / cfg.get("out_s", 0.12))
    if a <= 0:
        return frame
    k = min(1.0, t / cfg.get("count_s", 0.5)) if P.get("count") else 1.0
    size = cfg["size"]
    f = heavy(size)
    full = ImageDraw.Draw(frame).textlength(P["text"], font=f)
    if full > cfg["max_w"]:
        f = heavy(int(size * cfg["max_w"] / full))
    num = stamp(counted(P["text"], k), f, acc, glow=acc)
    cy = P.get("cy", cfg["cy"])  # "chest" numbers sit where the captions are (captions hide while it's up)
    place(frame, num, cfg["cx"], cy, spring(t, cfg.get("pop_s", 0.2)), a)
    if P.get("tag") and t >= cfg.get("tag_at", 0.18):
        tg = stamp(P["tag"], heavy(cfg.get("tag_size", 46), index=7), WHITE, stroke=5)
        place(frame, tg, cfg["cx"], cy + num.height / 2 - 6, spring(t - cfg.get("tag_at", 0.18), 0.16, 0.85, 1.04), a)
    return frame


def versus(g, t, W, H, acc, pip):
    """A small number against a big one over the dimmed, blurred speaker: A in white, a line draws down,
    B lands in green and counts up. params: a {num, label}, b {num, label}, b_t (seconds in, when B lands)."""
    cfg, P = g["_cfg"], g["params"]
    a = fade(g, t, cfg)
    frame = scrim(W, H, a, cfg)
    cx, y = cfg["cx"], cfg["y_top"]
    bt = P.get("b_t", 0.9)
    A = stamp(P["a"]["num"], heavy(cfg["a_size"]), WHITE, stroke=6)
    place(frame, A, cx, y + 80, spring(t, 0.2, 0.8, 1.06), a)
    la = stamp(P["a"]["label"], heavy(cfg["label_size"], index=7), (190, 194, 204, 255), stroke=4)
    place(frame, la, cx, y + 195, 1.0, a * min(1.0, t / 0.15))
    k = ease((t - 0.25) / max(0.2, bt - 0.3))   # the line reaches B as B lands
    if k > 0:
        ImageDraw.Draw(frame).rounded_rectangle([cx - 4, y + 262, cx + 4, y + 262 + 110 * k], 4, fill=(255, 255, 255, int(200 * a)))
    if t >= bt:
        tb = t - bt
        B = stamp(counted(P["b"]["num"], min(1.0, tb / cfg.get("count_s", 0.45))), heavy(cfg["b_size"]), acc, glow=acc)
        place(frame, B, cx, y + 500, spring(tb, 0.22, 0.7, 1.12), a)
        lb = stamp(P["b"]["label"], heavy(cfg["label_size"], index=7), WHITE, stroke=4)
        place(frame, lb, cx, y + 650, 1.0, a * min(1.0, tb / 0.15))
    return frame


def calls(g, t, W, H, acc, pip):
    """Missed calls stacking up over the dimmed speaker while a red badge counts to n ("30 calls a month").
    Drawn, not a screenshot: it shows the line, it is not proof. params: n, label?"""
    cfg, P = g["_cfg"], g["params"]
    a = fade(g, t, cfg)
    frame = scrim(W, H, a, cfg)
    n, rows, every = P["n"], cfg.get("rows", 4), cfg.get("every_s", 0.11)
    landed = min(n, int(t / every) + 1)
    x0, x1, y0, rh, gap = cfg["x0"], cfg["x1"], cfg["y_top"], cfg["row_h"], 18
    f1, f2 = heavy(52, index=7), heavy(38, index=5)
    for r in range(min(rows, landed)):
        idx = landed - r                       # newest on top
        age = t - (idx - 1) * every
        slide = (1 - ease(age / 0.14)) * -40 if r == 0 else 0
        y = y0 + r * (rh + gap) + slide
        al = int(250 * a * (1 - 0.12 * r) * (min(1.0, age / 0.1) if r == 0 else 1))
        row = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(row)
        d.rounded_rectangle([x0, y, x1, y + rh], 36, fill=(244, 244, 247, al))
        d.rounded_rectangle([x0 + 26, y + 26, x0 + 26 + rh - 52, y + rh - 26], 18, fill=(52, 199, 89, al))
        ix, iy = x0 + 26 + (rh - 52) / 2, y + rh / 2      # a handset: two dots joined by an arc
        d.arc([ix - 22, iy - 22, ix + 22, iy + 22], 20, 160, fill=(255, 255, 255, al), width=9)
        d.text((x0 + rh + 8, y + 30), P.get("label", "Missed Call"), font=f1, fill=(225, 45, 40, al))
        d.text((x0 + rh + 8, y + 96), "mobile", font=f2, fill=(110, 114, 124, al))
        frame = Image.alpha_composite(frame, row)
    done = landed >= n
    pulse = spring(t - (n - 1) * every, 0.2, 0.9, 1.15) if done else 1 + 0.05 * (1 - (t % every) / every)
    num = stamp(str(landed), heavy(cfg.get("badge_size", 110)), WHITE, stroke=0)
    bw, bh = max(200, num.width - 120 + 110) * pulse, 170 * pulse
    bx, by = cfg["cx"], y0 - 130
    ImageDraw.Draw(frame).rounded_rectangle([bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2], bh / 2, fill=(255, 59, 48, int(255 * a)))
    place(frame, num, bx, by - 6, pulse, a)
    return frame


def wrap(words, f, max_w, d):
    """Greedy line wrap of word list at font f; returns list of lines (each a list of word indexes)."""
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join(words[j] for j in cur + [i])
        if cur and d.textlength(test, font=f) > max_w:
            lines.append(cur)
            cur = [i]
        else:
            cur.append(i)
    if cur:
        lines.append(cur)
    return lines


def kinetic(frame, words, hero, t, cfg, acc, cx, cy, size, every, lead=0.0):
    """Words slamming in one by one (spring per word), centred lines, hero words in the accent.
    Returns the bottom y of the block."""
    d = ImageDraw.Draw(frame)
    f = heavy(size)
    lines = wrap(words, f, cfg["max_w"], d)
    while len(lines) > cfg.get("max_lines", 3) and size > 54:
        size -= 6
        f = heavy(size)
        lines = wrap(words, f, cfg["max_w"], d)
    lh = int(size * 1.12)
    top = cy - lh * len(lines) / 2
    space = d.textlength(" ", font=f)
    k = 0
    for li, idxs in enumerate(lines):
        widths = [d.textlength(words[i], font=f) for i in idxs]
        x = cx - (sum(widths) + space * (len(idxs) - 1)) / 2
        y = top + li * lh + lh / 2
        for i, wd in zip(idxs, widths):
            tw = t - lead - k * every
            k += 1
            if tw > 0:
                bare = "".join(ch for ch in words[i].lower() if ch.isalnum())
                fill = acc if bare in hero else WHITE
                st = stamp(words[i], f, fill, glow=acc if bare in hero else None, stroke=max(6, size // 14))
                place(frame, st, x + wd / 2, y + (1 - ease(tw / 0.18)) * 26, spring(tw, 0.18, 0.6, 1.12), min(1.0, tw / 0.08))
            x += wd + space
    return top + lh * len(lines)


def heroes(P):
    """Words to colour: the ones listed, plus any number, money or percentage in the text."""
    hs = {"".join(ch for ch in w.lower() if ch.isalnum()) for w in P.get("hero", [])}
    hs |= {"".join(ch for ch in w.lower() if ch.isalnum()) for w in P["text"].split() if any(c.isdigit() for c in w)}
    return hs


def hooktitle(g, t, W, H, acc, pip):
    """The hook in big kinetic words at the top of the frame for the first 2 to 3 seconds, landing word by
    word with the speaker. No box or banner: the words are the graphic. Leaves as it came, sliding up.
    params: text, hero? (words to colour)"""
    cfg, P = g["_cfg"], g["params"]
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out = max(0.0, min(1.0, (g["dur"] - t) / cfg.get("out_s", 0.2)))
    if out <= 0:
        return frame
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    kinetic(layer, P["text"].split(), heroes(P), t, cfg, acc, cfg["cx"], cfg["cy"], cfg["size"], cfg.get("word_every_s", 0.09))
    if out < 1:
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0, 0, 0, 1, (1 - out) * 40))
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * out)))
    return Image.alpha_composite(frame, layer)


def cta(g, t, W, H, acc, pip):
    """The end card over the dimmed, blurred speaker for the last 2 to 3 seconds: the ask in big words,
    an optional small line under it, and an accent arrow nudging down to the ad's button.
    params: text, hero?, sub?"""
    cfg, P = g["_cfg"], g["params"]
    a = fade(g, t, cfg)
    frame = scrim(W, H, a, cfg)
    bottom = kinetic(frame, P["text"].split(), heroes(P), t, cfg, acc, cfg["cx"], cfg["cy"], cfg["size"], cfg.get("word_every_s", 0.07))
    n = len(P["text"].split())
    if P.get("sub"):
        ts = t - n * cfg.get("word_every_s", 0.07) - 0.1
        if ts > 0:
            sb = stamp(P["sub"], heavy(cfg.get("sub_size", 50), index=7), (220, 224, 230, 255), stroke=4)
            place(frame, sb, cfg["cx"], bottom + 60, 1.0, a * min(1.0, ts / 0.15))
            bottom += 110
    ta = t - n * cfg.get("word_every_s", 0.07) - 0.25
    if ta > 0:
        bob = 14 * math.sin(ta * 2 * math.pi * 1.6)
        ax, ay = cfg["cx"], max(bottom + 90, cfg.get("arrow_y", 1180)) + bob
        al = int(255 * a * min(1.0, ta / 0.15))
        d = ImageDraw.Draw(frame)
        d.rounded_rectangle([ax - 14, ay - 110, ax + 14, ay + 10], 14, fill=acc[:3] + (al,))
        d.polygon([(ax - 72, ay - 6), (ax + 72, ay - 6), (ax, ay + 76)], fill=acc[:3] + (al,))
    return frame


def steps(g, t, W, H, acc, pip):
    """An animated list over the dimmed speaker: each item ticks in as it is said (\"three things\", the steps
    of a process). params: title?, items [{text, t}] (t = seconds into the visual when that item lands)."""
    cfg, P = g["_cfg"], g["params"]
    a = fade(g, t, cfg)
    frame = scrim(W, H, a, cfg)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    frame, base_ = lay, frame   # draw the list on its own layer, then drift it so the frame never freezes
    y = cfg["y_top"]
    if P.get("title"):
        tt = stamp(P["title"], heavy(cfg.get("title_size", 70)), WHITE, stroke=6)
        place(frame, tt, cfg["cx"], y, spring(t, 0.18, 0.8, 1.06), a)
        y += 150
    fi, fn = heavy(cfg.get("item_size", 62), index=7), heavy(cfg.get("num_size", 54))
    d = ImageDraw.Draw(frame)
    for k, it in enumerate(P["items"][:cfg.get("max_items", 4)]):
        ti = t - it.get("t", 0.35 + k * 0.6)
        if ti <= 0:
            continue
        al = a * min(1.0, ti / 0.12)
        slide = (1 - ease(ti / 0.22)) * -60
        cx0 = cfg["x0"] + 52 + slide
        r = 44 * spring(ti, 0.2, 0.6, 1.12)
        d.ellipse([cx0 - r, y - r, cx0 + r, y + r], fill=acc[:3] + (int(255 * al),))
        nm = stamp(str(k + 1), fn, (12, 14, 18, 255), stroke=0)
        place(frame, nm, cx0, y - 2, 1.0, al)
        tx = stamp(it["text"], fi, WHITE, stroke=5)
        if tx.width > cfg["x1"] - cfg["x0"] - 120 + 120:
            tx = stamp(it["text"], heavy(int(cfg.get("item_size", 62) * 0.8), index=7), WHITE, stroke=5)
        frame.alpha_composite(_fade(tx, al), (int(cx0 + 70 - 60), int(y - tx.height / 2)))
        y += cfg.get("row_gap", 150)
    z = 1.0 + 0.03 * min(1.0, t / max(g["dur"], 0.1))   # a slow push, about 3% over the visual
    zl = frame.resize((round(W * z), round(H * z)), Image.BILINEAR)
    ox, oy = round((zl.width - W) * cfg["cx"] / W), round((zl.height - H) * 0.45)
    return Image.alpha_composite(base_, zl.crop((ox, oy, ox + W, oy + H)))


def _fade(layer, al):
    if al < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * al)))
    return layer


KINDS = {"step": step, "counter": counter, "follow": follow, "shot": shot, "bignum": bignum, "versus": versus, "calls": calls,
         "hooktitle": hooktitle, "cta": cta, "steps": steps}


def main():
    job = job_dir(sys.argv[1])
    edit, style = load_edit(job)
    W, H, fps = style["canvas"]["w"], style["canvas"]["h"], style["canvas"]["fps"]
    acc = hexrgba(style["colours"]["accent"])
    pip = style["graphics"].get("pip", {"box": [60, 980, 400, 430], "radius": 34})
    tail = style["graphics"].get("tail_margin_s", 0.1)
    out = job / "graphics-build"
    out.mkdir(exist_ok=True)
    for g in edit["graphics"]:
        fn = KINDS.get(g["kind"])
        if not fn:
            continue
        g["_job"], g["_cfg"] = job, style["graphics"].get(g["kind"], {})
        n = round((g["dur"] + tail) * fps)
        mov = out / f"{g['id']}.mov"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(fps),
                               "-i", "-", "-c:v", "qtrle", str(mov)], stdin=subprocess.PIPE)
        for i in range(n):
            t = i / fps
            frame = fn(g, t, W, H, acc, pip) if t < g["dur"] else Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ff.stdin.write(frame.tobytes())
        ff.stdin.close()
        if ff.wait():
            sys.exit(f"{g['id']}: ffmpeg failed")
        print(f"{g['id']:10} {g['kind']:8} {g['dur']:.2f}s -> {mov.name}")
    boxes = {}
    for g in edit["graphics"]:   # where each premium visual paints, for qa_gate's Instagram-safe check
        c = style["graphics"].get(g["kind"], {})
        if g["kind"] == "versus":
            boxes[g["id"]] = [c["cx"] - 400, c["y_top"], c["cx"] + 400, c["y_top"] + 700]
        elif g["kind"] == "calls":
            boxes[g["id"]] = [c["x0"], c["y_top"] - 230, c["x1"], c["y_top"] + c["rows"] * (c["row_h"] + 18)]
        elif g["kind"] == "bignum":
            cy_ = g.get("params", {}).get("cy", c["cy"])
            boxes[g["id"]] = [c["cx"] - c["max_w"] // 2, cy_ - 130, c["cx"] + c["max_w"] // 2, cy_ + 150]
        elif g["kind"] in ("hooktitle", "cta"):
            hh = c["size"] * 1.12 * c.get("max_lines", 3) / 2
            boxes[g["id"]] = [c["cx"] - c["max_w"] // 2, int(c["cy"] - hh), c["cx"] + c["max_w"] // 2, int(c["cy"] + hh)]
        elif g["kind"] == "steps":
            boxes[g["id"]] = [c["x0"], c["y_top"] - 60, c["x1"], c["y_top"] + 150 + c.get("max_items", 4) * c.get("row_gap", 150)]
    (out / "boxes.json").write_text(json.dumps(boxes, indent=1))


if __name__ == "__main__":
    main()
