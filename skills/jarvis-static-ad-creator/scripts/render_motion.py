#!/usr/bin/env python3
"""Motion ads: the static ad templates as 7 second animated videos (Meta runs them as video ads).

usage: python3 render_motion.py spec.json out_dir [--only id] [--sizes story,feed]

Same spec as render_static.py. Per template:
  callout: who slides in, the big line slams in word by word (accent words glow), the sub rises, the next step
           bobs. Background: the brand colour as a slow moving gradient with grain, never a flat fill.
  post:    the post card rises, name and avatar pop, lines land one by one, accent words get a marker sweep.
  scene:   the phone shakes, missed calls drop in one by one with a red counter, then the line slams in.
Text stays inside Instagram's safe area (same bands as render_static.py). Output: H.264 MP4, 30 fps, no audio
(Meta plays feed video muted; add sound in Ads Manager if wanted), plus a poster frame PNG.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_static import F, HANDSET, M, SIZES, lum, rgb, wrap  # noqa: E402

FPS, DUR = 30, 7.0


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def spring(t, s=0.22, lo=0.6, peak=1.12):
    if t <= 0:
        return lo
    p = min(1.0, t / s)
    return lo + (peak - lo) * (p / 0.6) if p < 0.6 else peak + (1 - peak) * ((p - 0.6) / 0.4)


def shade(h, f):
    r, g, b = (int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    c = lambda v: max(0, min(255, int(v * f if f < 1 else v + (255 - v) * (f - 1))))
    return (c(r), c(g), c(b))


class Backdrop:
    """Brand colour as a slow drifting two-light gradient plus film grain, precomputed at low res."""

    def __init__(self, w, h, base, seed=3):
        self.w, self.h = w, h
        self.c0 = np.array(shade(base, 0.62), float)
        self.c1 = np.array(shade(base, 1.0), float)
        self.c2 = np.array(shade(base, 1.22), float)
        ys, xs = np.mgrid[0:h // 4, 0:w // 4]
        self.xs, self.ys = xs / (w / 4), ys / (h / 4)
        rng = np.random.default_rng(seed)
        self.grain = Image.fromarray((rng.normal(128, 22, (h, w))).clip(0, 255).astype(np.uint8), "L")

    def at(self, t):
        ax, ay = 0.25 + 0.12 * math.sin(t * 0.7), 0.22 + 0.06 * math.cos(t * 0.5)
        bx, by = 0.85 + 0.08 * math.cos(t * 0.6), 0.82 + 0.05 * math.sin(t * 0.8)
        da = np.exp(-(((self.xs - ax) ** 2) + ((self.ys - ay) * 0.7) ** 2) / 0.12)
        db = np.exp(-(((self.xs - bx) ** 2) + ((self.ys - by) * 0.7) ** 2) / 0.18)
        img = self.c0 + (self.c1 - self.c0) * db[..., None] * 0.9 + (self.c2 - self.c0) * da[..., None] * 0.75
        im = Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB").resize((self.w, self.h), Image.BILINEAR)
        g = Image.merge("RGB", [self.grain] * 3)
        return Image.blend(im, g, 0.035).convert("RGBA")


def word_layer(text, f, fill, glow=None):
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    x0, _, x1, _ = d0.textbbox((0, 0), text, font=f)
    asc, desc = f.getmetrics()
    y0, y1 = 0, asc + desc   # one box height for every word, so words share a baseline
    pad = 50
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - x0, pad - y0 + 6), text, font=f, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    if glow:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).text((pad - x0, pad - y0), text, font=f, fill=glow[:3] + (170,))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18)))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), text, font=f, fill=fill)
    return im, pad, x0, y0


def put(frame, layer, x, y, scale=1.0, alpha=1.0, anchor="lt"):
    if alpha <= 0:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.BILINEAR)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if anchor == "c":
        x, y = x - layer.width / 2, y - layer.height / 2
    frame.alpha_composite(layer, (round(x), round(y)))


class Words:
    """A text block laid out once; each word animates in on its own clock (slam with spring)."""

    def __init__(self, text, f, max_w, ink, hero=(), acc=None, lh=1.08):
        d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
        hero = {w.lower().strip(".,!?:") for w in hero}
        self.items, y, self.f = [], 0, f
        for line in wrap(d, text, f, max_w):
            x = 0
            for w in line.split(" "):
                if not w:
                    continue
                h = acc is not None and w.lower().strip(".,!?:") in hero
                lay, pad, x0, y0 = word_layer(w, f, acc if h else ink, glow=acc if h else None)
                self.items.append((w, x, y, lay, pad, h))
                x += d.textlength(w + " ", font=f)
            y += f.size * lh
        self.h = y

    def draw(self, frame, ox, oy, t, every=0.08, start=0.0):
        for k, (w, x, y, lay, pad, h) in enumerate(self.items):
            tw = t - start - k * every
            if tw <= 0:
                continue
            sc = spring(tw, 0.2, 0.55, 1.14 if h else 1.08)
            cx, cy = ox + x + (lay.width - 2 * pad) / 2, oy + y + self.f.size * 0.55 + (1 - ease(tw / 0.2)) * 30
            put(frame, lay, cx, cy, sc, min(1.0, tw / 0.08), anchor="c")
        return len(self.items) * every


def callout(ad, brand, w, h, top, bottom, right):
    bd = Backdrop(w, h, brand["primary"])
    ink = rgb("#FFFFFF" if lum(brand["primary"]) < 0.55 else "#111418")
    acc = rgb(brand["accent"])
    mw, k = right - M, ad.get("_k", 1.0)
    who = word_layer(ad["who"], F("ui-bold", int(54 * k), brand), acc)[0]
    big = Words(ad["line"], F("display", int((120 if h > 1500 else 104) * k), brand), mw, ink, ad.get("hero", []), acc, 1.04)
    sub = Words(ad["sub"], F("ui", int(46 * k), brand), mw * 0.95, ink[:3] + (225,), lh=1.3)
    nxt = word_layer(ad["next"], F("ui-bold", int(48 * k), brand), acc)[0]
    total = 70 * k + 40 + big.h + 60 + sub.h + 60 + 60
    y0 = max(top, (top + bottom - total) / 2)
    callout.total = total

    def frame(t):
        fr = bd.at(t)
        y = y0
        a = ease((t - 0.15) / 0.35)
        put(fr, who, M - 50 - (1 - a) * 80, y - 50, 1.0, a)
        y += 70 * k + 40
        big.draw(fr, M, y, t, 0.085, 0.45)
        y += big.h + 60
        ts = t - (0.45 + len(big.items) * 0.085 + 0.25)
        for (w, x, yy, lay, pad, hh) in sub.items:
            put(fr, lay, M + x - pad, y + yy - pad + (1 - ease(ts / 0.4)) * 24, 1.0, ease(ts / 0.4))
        y += sub.h + 60
        tn = ts - 0.5
        if tn > 0:
            put(fr, nxt, M - 50, y - 50, 1.0, ease(tn / 0.3))
            d = ImageDraw.Draw(fr)
            ax, ay = M + nxt.width - 100 + 28, y + 30 * k + 8 * math.sin(tn * 2 * math.pi * 1.4)
            al = int(255 * ease(tn / 0.3))
            d.polygon([(ax, ay - 14), (ax + 30, ay - 14), (ax + 15, ay + 14)], fill=acc[:3] + (al,))
        return fr
    return frame


def post(ad, brand, w, h, top, bottom, right):
    dark = ad.get("dark", True)
    bgh, ink, mute = ("#0B0C0E", "#F4F5F7", "#8A8F98") if dark else ("#FFFFFF", "#0F1419", "#536471")
    bd = Backdrop(w, h, "#1A1D24" if dark else "#F1F2F5")
    acc = rgb(brand["accent"])
    mw, k = right - M - 60, ad.get("_k", 1.0)
    f = F("ui-bold", int(62 * k), brand)
    paras = [p for p in ad["text"].split("\n\n")]
    blocks = [Words(p, f, mw, rgb(ink), ad.get("hero", []), acc, 1.26) for p in paras]
    head = 150
    body_h = sum(b.h for b in blocks) + 40 * (len(blocks) - 1)
    card_h = head + body_h + 70
    post.total = card_h
    cx0, cx1 = M - 30, right + 30
    cy0 = max(top, (top + bottom - card_h) / 2)
    ini = "".join(p[0] for p in brand["name"].split()[:2]).upper()

    def frame(t):
        fr = bd.at(t)
        a = ease(t / 0.45)
        y = cy0 + (1 - a) * 60
        card = Image.new("RGBA", fr.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(card)
        d.rounded_rectangle([cx0, y, cx1, y + card_h], 44, fill=rgb(bgh, int(255 * a)))
        sh = card.filter(ImageFilter.GaussianBlur(30))
        fr.alpha_composite(Image.eval(sh, lambda v: v // 2))
        fr.alpha_composite(card)
        d = ImageDraw.Draw(fr)
        r = 46
        ta = t - 0.3
        if ta > 0:
            s = spring(ta, 0.2, 0.5, 1.1)
            ax, ay = cx0 + 40 + r, y + 40 + r
            d.ellipse([ax - r * s, ay - r * s, ax + r * s, ay + r * s], fill=rgb(brand["primary"]))
            fi = F("ui-bold", 38, brand)
            d.text((ax - d.textlength(ini, font=fi) / 2, ay - 24), ini, font=fi, fill=(255, 255, 255, 255))
            al = int(255 * ease(ta / 0.3))
            d.text((cx0 + 40 + 2 * r + 24, y + 48), brand["name"], font=F("ui-bold", 42, brand), fill=rgb(ink, al))
            d.text((cx0 + 40 + 2 * r + 24, y + 96), brand["handle"], font=F("ui", 34, brand), fill=rgb(mute, al))
        yy, start = y + head, 0.7
        for b in blocks:
            for (wd, x, wy, lay, pad, hh) in b.items:
                tl = t - start - wy / (f.size * 1.26) * 0.45
                if tl <= 0:
                    continue
                if hh:  # a marker sweep under accent words
                    sw = ease((tl - 0.25) / 0.35)
                    if sw > 0:
                        ww = lay.width - 2 * pad
                        ImageDraw.Draw(fr).rounded_rectangle([cx0 + 40 + x - 6, yy + wy + f.size * 0.86, cx0 + 40 + x - 6 + (ww + 12) * sw, yy + wy + f.size * 1.12], 8, fill=acc[:3] + (150,))
                put(fr, lay, cx0 + 40 + x - pad, yy + wy - pad + (1 - ease(tl / 0.3)) * 18, 1.0, ease(tl / 0.25))
            n_lines = round(b.h / (f.size * 1.26))
            start += 0.45 * n_lines + 0.35
            yy += b.h + 40
        return fr
    return frame


def scene(ad, brand, w, h, top, bottom, right):
    bd = Backdrop(w, h, brand["primary"])
    ink = rgb("#FFFFFF" if lum(brand["primary"]) < 0.55 else "#111418")
    acc = rgb(brand["accent"])
    mw, k = right - M, ad.get("_k", 1.0)
    rows = ad.get("rows", [])
    rh, gap = int(128 * k), int(22 * k)
    big = Words(ad["line"], F("display", int((104 if h > 1500 else 90) * k), brand), mw, ink, ad.get("hero", []), acc, 1.04)
    sub = Words(ad["sub"], F("ui", int(44 * k), brand), mw, ink[:3] + (225,), lh=1.3)
    stack_h = len(rows) * (rh + gap)
    total = 90 + stack_h + 60 + big.h + 40 + sub.h
    y0 = max(top, (top + bottom - total) / 2)
    scene.total = total
    fl, fs = F("ui-bold", int(44 * k), brand), F("ui", int(32 * k), brand)
    every, t_rows = 0.55, 0.35

    def card(i, label, when, al):
        c = Image.new("RGBA", (right - 12 - M, rh), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.rounded_rectangle([0, 0, c.width, rh], 34, fill=(245, 246, 248, al))
        b = int(24 * k)
        d.rounded_rectangle([24, b, 24 + rh - 2 * b, rh - b], 18, fill=(52, 199, 89, al))
        n = (rh - 2 * b) * 4
        ic = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        ImageDraw.Draw(ic).polygon([(x * n / 24, y * n / 24) for x, y in HANDSET], fill=(255, 255, 255, al))
        ic = ic.resize((int((rh - 2 * b) * 0.62),) * 2, Image.LANCZOS)
        c.alpha_composite(ic, (24 + (rh - 2 * b - ic.width) // 2, (rh - ic.height) // 2))
        d.text((rh + 4, int(22 * k)), label, font=fl, fill=(225, 45, 40, al))
        d.text((rh + 4, int(74 * k)), when, font=fs, fill=(110, 114, 124, al))
        return c

    cards = [card(i, l, wn, 255) for i, (l, wn) in enumerate(rows)]

    def frame(t):
        fr = bd.at(t)
        y = y0 + 90
        n_in = 0
        for i, c in enumerate(cards):
            ti = t - t_rows - i * every
            if ti <= 0:
                continue
            n_in += 1
            drop = (1 - ease(ti / 0.28)) * -90
            shake = 10 * math.sin(ti * 60) * max(0.0, 1 - ti / 0.25)   # the phone buzzes as each one lands
            age = len(rows) - 1 - i
            pos = y + i * (rh + gap)
            put(fr, c, M + shake, pos + drop, 1.0, min(1.0, ti / 0.12) * (1 - 0.12 * age))
        if n_in:
            lt = t - t_rows - (n_in - 1) * every
            s = spring(lt, 0.18, 0.7, 1.25)
            d = ImageDraw.Draw(fr)
            bx, by, r = right - 30, y - 20, 40 * s
            d.ellipse([bx - r, by - r, bx + r, by + r], fill=(255, 59, 48, 255))
            fb = F("ui-bold", int(44 * s), brand)
            num = str(n_in)
            d.text((bx - d.textlength(num, font=fb) / 2, by - 27 * s), num, font=fb, fill=(255, 255, 255, 255))
        yb = y + stack_h + 60
        tb = t_rows + len(rows) * every + 0.2
        big.draw(fr, M, yb, t, 0.08, tb)
        ts = t - (tb + len(big.items) * 0.08 + 0.25)
        for (wd, x, yy, lay, pad, hh) in sub.items:
            put(fr, lay, M + x - pad, yb + big.h + 40 + yy - pad + (1 - ease(ts / 0.4)) * 20, 1.0, ease(ts / 0.4))
        return fr
    return frame


TEMPLATES = {"callout": callout, "post": post, "scene": scene}


def main():
    import json
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    sizes = sys.argv[sys.argv.index("--sizes") + 1].split(",") if "--sizes" in sys.argv else ["story", "feed"]
    for ad in spec["ads"]:
        if only and ad["id"] != only:
            continue
        for name in sizes:
            w, h, top, bottom, right = SIZES[name]
            tpl = TEMPLATES[ad["template"]]
            for k in (1.0, 0.94, 0.88, 0.82, 0.76, 0.7):   # shrink the type until the layout fits the safe band
                fn = tpl(dict(ad, _k=k), spec["brand"], w, h, top, bottom, right)
                if tpl.total <= bottom - top:
                    break
            else:
                sys.exit(f"{ad['id']}: too much text for {w}x{h}; shorten it")
            p = out / f"{ad['id']}-{'4x5' if name == 'feed' else '9x16'}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                                   "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p)], stdin=subprocess.PIPE)
            for i in range(int(DUR * FPS)):
                ff.stdin.write(fn(i / FPS).convert("RGB").tobytes())
            ff.stdin.close()
            if ff.wait():
                sys.exit(f"{p.name}: ffmpeg failed")
            fn(DUR - 0.05).convert("RGB").save(p.with_suffix(".png"))
            print(p)


if __name__ == "__main__":
    main()
