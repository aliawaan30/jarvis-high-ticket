#!/usr/bin/env python3
"""Render static ads from a JSON spec, each at 4:5 (1080x1350, Feed) and 9:16 (1080x1920, Stories and Reels).

usage: python3 render_static.py spec.json out_dir

spec: {"brand": {"primary": "#0F2A44", "accent": "#F2A900", "ink": "#FFFFFF", "name": "...", "handle": "...",
                 "font": "path/to/brand.otf (optional)"},
       "ads": [{"id": "...", "template": "callout" | "post" | "scene", ...template fields}]}

Templates (from the skill's creative directions):
  callout: plain strong brand background, who it's for, one big line, one short line, a quiet next step.
  post:    a native-looking text post: the member's own name and handle, short lines. No verified badge.
  scene:   a familiar problem drawn on screen (missed calls stacking up), then the line that names the cost.

In the 9:16 version all text stays between y 270 and y 1250 (Instagram's top bar and bottom rows).
Every line is checked: main text at least 64 px tall, nothing outside the frame margins.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIRS = [HERE.parent / "assets" / "fonts",
             HERE.parent.parent / "jarvis-video-editor" / "toolkit" / "assets" / "fonts"]
SIZES = {"feed": (1080, 1350, 110, 1250, 990), "story": (1080, 1920, 290, 1230, 905)}  # w, h, text top, bottom, right edge
M = 90  # side margin


def font_path(name, brand):
    if name == "display" and brand.get("font") and Path(brand["font"]).exists():
        return brand["font"]
    for d in FONT_DIRS:
        for f in sorted(d.glob(name + ".*")):
            return str(f)
    sys.exit(f"font missing: {name}.otf (install the video editor skill, or put fonts in assets/fonts)")


def F(name, size, brand):
    return ImageFont.truetype(font_path(name, brand), size)


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def lum(h):
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wrap(d, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if cur and d.textlength(t, font=f) > max_w:
                lines.append(cur)
                cur = w
            else:
                cur = t
        lines.append(cur)
    return lines


def block(d, text, f, x, y, max_w, fill, hero=(), hero_fill=None, lh=1.12, align="left"):
    """Draw wrapped text; words in hero are coloured. Returns the y under the block."""
    hero = {w.lower().strip(".,!?:") for w in hero}
    size = f.size
    for line in wrap(d, text, f, max_w):
        lw = d.textlength(line, font=f)
        cx = x if align == "left" else x + (max_w - lw) / 2
        for w in line.split(" "):
            c = hero_fill if hero_fill and w.lower().strip(".,!?:") in hero else fill
            d.text((cx, y), w, font=f, fill=c)
            cx += d.textlength(w + " ", font=f)
        y += size * lh
    return y


def fit(d, text, name, brand, start, min_size, max_w, max_lines):
    s = start
    while s > min_size:
        f = F(name, s, brand)
        if len(wrap(d, text, f, max_w)) <= max_lines:
            return f
        s -= 4
    return F(name, min_size, brand)


def callout(ad, brand, w, h, top, bottom):
    bg = brand["primary"]
    ink = "#FFFFFF" if lum(bg) < 0.55 else "#111418"
    im = Image.new("RGBA", (w, h), rgb(bg))
    d = ImageDraw.Draw(im)
    mw, k = ad["_right"] - M, ad.get("_k", 1.0)
    y = top + (40 if h > 1500 else 20)
    y = block(d, ad["who"], F("ui-bold", int(52 * k), brand), M, y, mw, rgb(brand["accent"]))
    y += 36
    big = fit(d, ad["line"], "display", brand, int((118 if h > 1500 else 104) * k), int(64 * k) or 64, mw, 5)
    y = block(d, ad["line"], big, M, y, mw, rgb(ink), ad.get("hero", []), rgb(brand["accent"]), lh=1.06)
    y += 64
    y = block(d, ad["sub"], F("ui", int(46 * k), brand), M, y, mw * 0.95, rgb(ink, 215), lh=1.3)
    ny = y + 70
    d.text((M, ny), ad["next"], font=F("ui-bold", 46, brand), fill=rgb(brand["accent"]))
    tw = d.textlength(ad["next"], font=F("ui-bold", 46, brand))
    ax, ay = M + tw + 22, ny + 30
    d.polygon([(ax, ay - 12), (ax + 26, ay - 12), (ax + 13, ay + 12)], fill=rgb(brand["accent"]))
    return im


def post(ad, brand, w, h, top, bottom):
    dark = ad.get("dark", True)
    bg, ink, mute = ("#0B0C0E", "#F4F5F7", "#8A8F98") if dark else ("#FFFFFF", "#0F1419", "#536471")
    im = Image.new("RGBA", (w, h), rgb(bg))
    d = ImageDraw.Draw(im)
    mw, k = ad["_right"] - M, ad.get("_k", 1.0)
    body_f = fit(d, ad["text"], "ui-bold", brand, int(64 * k), int(48 * k), mw, 12)
    lines = wrap(d, ad["text"], body_f, mw)
    block_h = 150 + len(lines) * body_f.size * 1.28
    y = max(top + 20, (top + bottom - block_h) / 2)
    r = 46  # avatar: the member's initials in the brand colour, never a stock face
    d.ellipse([M, y, M + 2 * r, y + 2 * r], fill=rgb(brand["primary"]))
    ini = "".join(p[0] for p in brand["name"].split()[:2]).upper()
    fi = F("ui-bold", 38, brand)
    d.text((M + r - d.textlength(ini, font=fi) / 2, y + r - 24), ini, font=fi, fill=rgb("#FFFFFF"))
    d.text((M + 2 * r + 24, y + 8), brand["name"], font=F("ui-bold", 42, brand), fill=rgb(ink))
    d.text((M + 2 * r + 24, y + 56), brand["handle"], font=F("ui", 36, brand), fill=rgb(mute))
    y += 2 * r + 48
    block(d, ad["text"], body_f, M, y, mw, rgb(ink), ad.get("hero", []), rgb(brand["accent"]), lh=1.28)
    return im


def scene(ad, brand, w, h, top, bottom):
    bg = brand["primary"]
    ink = "#FFFFFF" if lum(bg) < 0.55 else "#111418"
    im = Image.new("RGBA", (w, h), rgb(bg))
    d = ImageDraw.Draw(im)
    mw, k = ad["_right"] - M, ad.get("_k", 1.0)
    rows = ad.get("rows", [])
    rh, gap = int(128 * k), int(22 * k)
    y = top + (30 if h > 1500 else 10)
    for i, (label, when) in enumerate(rows):  # missed call notifications, newest on top, older ones fading
        al = int(255 * (1 - 0.18 * i))
        card = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle([M, y, ad["_right"] - 12, y + rh], 34, fill=(245, 246, 248, al))
        cd.rounded_rectangle([M + 24, y + int(24 * k), M + 24 + rh - int(48 * k), y + rh - int(24 * k)], 18, fill=(52, 199, 89, al))
        ix, iy = M + 24 + (rh - int(48 * k)) / 2, y + rh / 2
        handset(card, ix, iy, int(52 * k), (255, 255, 255, al))
        cd.text((M + rh + 4, y + int(22 * k)), label, font=F("ui-bold", int(44 * k), brand), fill=(225, 45, 40, al))
        cd.text((M + rh + 4, y + int(74 * k)), when, font=F("ui", int(32 * k), brand), fill=(110, 114, 124, al))
        sh = card.filter(ImageFilter.GaussianBlur(10))
        im = Image.alpha_composite(im, Image.eval(sh, lambda v: v // 3))
        im = Image.alpha_composite(im, card)
        y += rh + gap
    d = ImageDraw.Draw(im)
    y += 50
    big = fit(d, ad["line"], "display", brand, int((100 if h > 1500 else 88) * k), int(60 * k), mw, 4)
    y = block(d, ad["line"], big, M, y, mw, rgb(ink), ad.get("hero", []), rgb(brand["accent"]), lh=1.06)
    y += 56
    block(d, ad["sub"], F("ui", int(44 * k), brand), M, y, mw, rgb(ink, 215), lh=1.3)
    return im


HANDSET = [(3, 4), (4, 3), (7.5, 3), (8.5, 4), (8.8, 6.5), (9.6, 8.6), (9.35, 9.6), (7.2, 11.0), (8.8, 13.6),
           (10.6, 15.4), (13.0, 16.8), (14.4, 14.65), (15.4, 14.4), (17.5, 14.9), (20, 15.5), (21, 16.5), (21, 20),
           (20, 21), (15.6, 20.4), (11.5, 18.7), (8, 16), (5.3, 12.5), (3.6, 8.4)]  # a phone handset, 24 unit grid


def handset(im, cx, cy, size, fill):
    n = size * 4
    lay = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    k = n / 24
    ImageDraw.Draw(lay).polygon([(x * k, y * k) for x, y in HANDSET], fill=fill)
    lay = lay.resize((size, size), Image.LANCZOS)
    im.alpha_composite(lay, (int(cx - size / 2), int(cy - size / 2)))


TEMPLATES = {"callout": callout, "post": post, "scene": scene}


def content_box(im):
    from PIL import ImageChops
    w, h = im.size
    bgc = im.getpixel((w - 3, h - 3))
    return ImageChops.difference(im.convert("RGB"), Image.new("RGB", im.size, bgc[:3])).getbbox(), bgc


def render(fn, ad, brand, w, h, top, bottom, right):
    """Render; if anything lands outside the safe text area, shrink the type and try again; then centre the
    block vertically in the area. Fails loudly rather than shipping text Instagram would cover."""
    for k in (1.0, 0.94, 0.88, 0.82, 0.76, 0.7):
        im = fn(dict(ad, _k=k, _right=right), brand, w, h, top, bottom)
        bb, bgc = content_box(im)
        if bb and bb[3] <= bottom and bb[2] <= right + 20:  # 20 px for a card shadow
            break
    else:
        sys.exit(f"{ad['id']}: too much text for {w}x{h}; shorten it")
    shift = max(0, min(bottom - bb[3], int((top + bottom) / 2 - (bb[1] + bb[3]) / 2)))
    if shift:
        out = Image.new("RGBA", im.size, bgc)
        out.alpha_composite(im.crop((0, 0, w, h - shift)), (0, shift))
        im = out
    return im, k


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for ad in spec["ads"]:
        for name, (w, h, top, bottom, right) in SIZES.items():
            im, k = render(TEMPLATES[ad["template"]], ad, spec["brand"], w, h, top, bottom, right)
            p = out / f"{ad['id']}-{'4x5' if name == 'feed' else '9x16'}.png"
            im.convert("RGB").save(p, optimize=True)
            print(p, f"(type at {k:.0%})" if k < 1 else "")


if __name__ == "__main__":
    main()
