#!/usr/bin/env python3
"""Photo-led ads: a real or generated photo as the hero, exact text on top, still and animated.

usage: python3 render_photo.py spec.json out_dir [--motion] [--only id]

spec: {"brand": {...as render_static.py},
       "ads": [{"id", "template": "headline" | "notify" | "postit", "photo": "path.png",
                "focus": [0.6, 0.45],   # where the subject is in the photo (x, y as fractions)
                "phone": [0.66, 0.63],  # optional: where a phone is in the photo, for the notify glow
                ...template fields}]}

  headline: the outcome in huge type in the open part of the photo (offer-first banner), one key word on an
            accent highlight block, a short line, a quiet next step.
  notify:   missed-call banners appear over the photo (glass cards), then the line that names the cost.
  postit:   a handwritten sticky note on the photo asking the question, then a short answer line.
The photo is fitted per size: if it's wider than the frame, the open sky (or wall) is extended to fill the
frame, so the subject is never cropped out. Text stays inside Instagram's safe area. --motion also writes a
7 second MP4 per size: slow push on the photo, words and cards landing.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_static import F, HANDSET, rgb  # noqa: E402

HERE = Path(__file__).resolve().parent
SIZES = {"feed": (1080, 1350, 110, 1250, 990), "story": (1080, 1920, 290, 1230, 905)}
M = 80
FPS, DUR = 30, 7.0


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def spring(t, s=0.22, lo=0.6, peak=1.1):
    if t <= 0:
        return lo
    p = min(1.0, t / s)
    return lo + (peak - lo) * (p / 0.6) if p < 0.6 else peak + (1 - peak) * ((p - 0.6) / 0.4)


def hand(size):
    fp = HERE.parent / "assets" / "fonts" / "hand.ttf"
    if not fp.exists():
        sys.exit("handwriting font missing: assets/fonts/hand.ttf (reinstall the static ad creator skill)")
    f = ImageFont.truetype(str(fp), size)
    try:
        f.set_variation_by_name("Bold")
    except Exception:
        pass
    return f


def fit_photo(path, w, h, focus, zoom=None):
    """Scale the photo to the frame. Landscape photos in a tall frame keep the subject whole: the photo is
    scaled so the subject fits the width, anchored to the bottom, and the open top (sky) is extended upward
    from the photo's own top rows, feathered so there is no seam. Returns (canvas, scale, (ox, oy))."""
    im = Image.open(path).convert("RGB")
    pw, ph = im.size
    s = zoom or max(w / pw, min(h / ph, 1.35 * w / pw))
    sw, sh = round(pw * s), round(ph * s)
    big = im.resize((sw, sh), Image.LANCZOS)
    ox = int(min(0, max(w - sw, w / 2 - focus[0] * sw)))
    oy = h - sh if sh < h else int(min(0, max(h - sh, h * 0.55 - focus[1] * sh)))
    canvas = Image.new("RGB", (w, h))
    top_std = np.asarray(big.crop((max(0, -ox), 0, max(0, -ox) + w, 40)).convert("L"), float).std() if oy > 0 else 0
    if oy > 0 and top_std > 22:
        # the top of the photo isn't open sky or a plain wall, so extending it would streak: fill the frame
        # with a blurred, darkened copy of the photo instead, and feather the photo into it
        cover = max(w / pw, h / ph)
        bg = im.resize((round(pw * cover), round(ph * cover)), Image.BILINEAR)
        bg = bg.crop(((bg.width - w) // 2, (bg.height - h) // 2, (bg.width - w) // 2 + w, (bg.height - h) // 2 + h))
        bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(40)), Image.new("RGB", (w, h), (10, 14, 20)), 0.45)
        canvas.paste(bg, (0, 0))
        band = min(160, sh // 4)
        mask = Image.new("L", big.size, 255)
        mask.paste(Image.linear_gradient("L").resize((big.width, band)), (0, 0))
        canvas.paste(big, (ox, oy), mask)
        return canvas.convert("RGBA"), s, (ox, oy)
    if oy > 0:  # extend the sky: per column, the photo's top colour, darkening slightly toward the top
        strip = big.crop((-ox, 0, -ox + w, 8)).resize((w, 1), Image.BOX).filter(ImageFilter.GaussianBlur(40))
        top = np.asarray(strip.resize((w // 8, 1), Image.BOX).resize((w, 1), Image.BILINEAR), float)[0]
        ys = np.linspace(0, 1, oy)[:, None, None]   # 0 at the top of the frame, 1 at the photo's edge
        sky = top[None, :, :] * (0.88 + 0.12 * ys)
        sky += np.random.default_rng(1).normal(0, 1.2, sky.shape)
        canvas.paste(Image.fromarray(sky.clip(0, 255).astype(np.uint8)), (0, 0))
    canvas.paste(big, (ox, oy))
    if oy > 0:  # feather the join: the photo's first 140 px fade in over the extended sky
        band = min(140, sh // 4)
        ext = np.asarray(canvas.crop((0, oy - 1, w, oy)), float).repeat(band, 0)
        ph_ = np.asarray(canvas.crop((0, oy, w, oy + band)), float)
        a = np.linspace(0, 1, band)[:, None, None] ** 1.5
        canvas.paste(Image.fromarray((ext * (1 - a) + ph_ * a).clip(0, 255).astype(np.uint8)), (0, oy))
    return canvas.convert("RGBA"), s, (ox, oy)


def text_layer(txt, f, fill, shadow=110):
    d0 = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    x0, _, x1, _ = d0.textbbox((0, 0), txt, font=f)
    asc, desc = f.getmetrics()
    pad = 40
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - x0, pad + 4), txt, font=f, fill=(0, 0, 0, shadow))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text((pad - x0, pad), txt, font=f, fill=fill)
    return im, pad


def wrap(txt, f, max_w):
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    lines, cur = [], ""
    for wd in txt.split():
        t = (cur + " " + wd).strip()
        if cur and d.textlength(t, font=f) > max_w:
            lines.append(cur)
            cur = wd
        else:
            cur = t
    return lines + [cur]


def put(frame, layer, x, y, scale=1.0, alpha=1.0):
    if alpha <= 0:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, round(layer.width * scale)), max(1, round(layer.height * scale))), Image.BILINEAR)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(layer, (round(x - layer.width / 2), round(y - layer.height / 2)))


def sky_ink(photo, box):
    """Dark or light text, whichever reads on this part of the photo."""
    region = np.asarray(photo.crop(box).convert("L"), float)
    return ("#0E1B2A", "#FFFFFF") if region.mean() > 140 else ("#FFFFFF", "#0E1B2A")


class Headline:
    def __init__(self, ad, brand, w, h, top, bottom, right, photo, k=1.0):
        self.w, self.h, self.top, self.bottom = w, h, top, bottom
        self.ink, self.alt = sky_ink(photo, (M, top, right, top + 400))
        self.acc = rgb(brand["accent"])
        f = F("display", int((118 if h > 1500 else 104) * k), brand)
        self.f = f
        self.lines = wrap(ad["line"], f, right - M)
        self.hero = {x.lower().strip(".,!?") for x in ad.get("hero", [])}
        self.sub = wrap(ad.get("sub", ""), F("ui-bold", int(44 * k), brand), right - M) if ad.get("sub") else []
        self.fs = F("ui-bold", int(44 * k), brand)
        self.next = ad.get("next")
        self.fn = F("ui-bold", int(42 * k), brand)
        self.height = len(self.lines) * f.size * 1.04 + (40 + len(self.sub) * self.fs.size * 1.3 if self.sub else 0)

    def draw(self, fr, t):
        d = ImageDraw.Draw(fr)
        y, k, f = self.top + 30, 0, self.f
        space = d.textlength(" ", font=f)
        for line in self.lines:
            x = M
            for wd in line.split(" "):
                tw = t - 0.4 - k * 0.09
                k += 1
                ww = d.textlength(wd, font=f)
                if tw > 0:
                    hero = wd.lower().strip(".,!?") in self.hero
                    if hero:  # an accent block sweeps in behind the word
                        sw = ease((tw - 0.1) / 0.25)
                        d.rounded_rectangle([x - 12, y + f.size * 0.12, x - 12 + (ww + 24) * sw, y + f.size * 1.02], 14, fill=self.acc)
                    lay, pad = text_layer(wd, f, rgb(self.alt if hero else self.ink), shadow=0 if hero or self.ink != "#FFFFFF" else 120)
                    put(fr, lay, x + ww / 2, y + f.size * 0.55 + (1 - ease(tw / 0.2)) * 26, spring(tw, 0.2, 0.6, 1.08), min(1.0, tw / 0.08))
                    d = ImageDraw.Draw(fr)
                x += ww + space
            y += f.size * 1.04
        ts = t - 0.4 - k * 0.09 - 0.2
        if self.sub and ts > 0:
            y += 40
            for line in self.sub:
                lay, pad = text_layer(line, self.fs, rgb(self.ink, 235), shadow=0 if self.ink != "#FFFFFF" else 120)
                put(fr, lay, M + lay.width / 2 - pad, y + self.fs.size * 0.55 + (1 - ease(ts / 0.4)) * 18, 1.0, ease(ts / 0.4))
                y += self.fs.size * 1.3
        tn = ts - 0.5
        if self.next and tn > 0:  # the next step sits on a dark pill low in the frame, over the photo
            lay, pad = text_layer(self.next, self.fn, (255, 255, 255, 255), shadow=0)
            pw, ph = lay.width - 2 * pad + 110, self.fn.size + 44
            px, py = M, self.bottom - ph - 10
            a = ease(tn / 0.3)
            pill = Image.new("RGBA", fr.size, (0, 0, 0, 0))
            ImageDraw.Draw(pill).rounded_rectangle([px, py, px + pw, py + ph], ph / 2, fill=(14, 18, 26, int(215 * a)))
            fr.alpha_composite(pill)
            put(fr, lay, px + 36 + (lay.width - 2 * pad) / 2, py + ph / 2, 1.0, a)
            ax, ay = px + pw - 46, py + ph / 2 + 4 * math.sin(tn * 9)
            ImageDraw.Draw(fr).polygon([(ax - 14, ay - 8), (ax + 14, ay - 8), (ax, ay + 10)], fill=self.acc[:3] + (int(255 * a),))


def glass_card(w_, h_, label, when, k, brand):
    c = Image.new("RGBA", (w_, h_), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, w_, h_], 32, fill=(248, 249, 251, 236))
    b = int(22 * k)
    s = h_ - 2 * b
    d.rounded_rectangle([22, b, 22 + s, b + s], 16, fill=(52, 199, 89, 255))
    n = s * 4
    ic = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ImageDraw.Draw(ic).polygon([(x * n / 24, y * n / 24) for x, y in HANDSET], fill=(255, 255, 255, 255))
    ic = ic.resize((int(s * 0.62),) * 2, Image.LANCZOS)
    c.alpha_composite(ic, (22 + (s - ic.width) // 2, b + (s - ic.height) // 2))
    d.text((22 + s + 22, int(20 * k)), label, font=F("ui-bold", int(42 * k), brand), fill=(226, 44, 38, 255))
    d.text((22 + s + 22, int(70 * k)), when, font=F("ui", int(32 * k), brand), fill=(96, 100, 110, 255))
    return c


def calm_band(base, box):
    """If the area behind the text is busy (not open sky or a plain wall), lay a soft dark wash behind it so
    white text reads. Returns the photo, changed or not."""
    region = np.asarray(base.crop(box).convert("L"), float)
    if region.std() < 38:
        return base
    w, h = base.size
    y1 = min(h, box[3] + 160)
    a = np.zeros((h, 1))
    a[:y1, 0] = 175 * np.clip((y1 - np.arange(y1)) / max(1, y1 - box[1]), 0, 1) ** 0.8
    wash = Image.new("RGBA", base.size, (8, 12, 20, 255))
    wash.putalpha(Image.fromarray(np.repeat(a, w, 1).astype(np.uint8)))
    return Image.alpha_composite(base, wash)


def render(ad, brand, size, motion):
    w, h, top, bottom, right = SIZES[size]
    if not Path(ad["photo"]).exists():
        sys.exit(f"{ad['id']}: photo not found: {ad['photo']}")
    base, s, (ox, oy) = fit_photo(ad["photo"], w, h, ad.get("focus", [0.5, 0.5]))
    pw, ph = Image.open(ad["photo"]).size
    limit = min(bottom, oy + ad.get("subject_top", 1.0) * ph * s - 24) if ad.get("subject_top") else bottom
    if limit - top < 320:  # no open space above the subject: text goes over the photo on a dark wash
        print(f"  note {ad['id']} {size}: little open space above the subject, text sits on a wash. "
              "A photo with the subject lower in the frame will look better.")
        limit = bottom
    for k in (1.0, 0.92, 0.85, 0.78, 0.72, 0.66):
        rows = ad.get("rows", [])
        if ad["template"] == "notify":
            n = len(rows) if k > 0.78 or size == "story" else min(len(rows), 2)
            rh, gap = int(118 * k), int(18 * k)
            hl = Headline(ad, brand, w, h, top + n * (rh + gap) + 40, bottom, right, base, k)
            need = top + n * (rh + gap) + 70 + hl.height
        elif ad["template"] == "postit":
            fh_ = hand(int(84 * k))
            nl = len(wrap(ad["note"], fh_, int((right - M) * 0.78) - 90))
            note_h = nl * fh_.size * 1.02 + 120
            need = top + 40 + note_h + 40 + (Headline(dict(ad, line=ad.get("answer", ""), sub=None), brand, w, h, 0, bottom, right, base, k * 0.8).height if ad.get("answer") else 0)
        else:
            need = top + 30 + Headline(dict(ad, sub=ad.get("sub")), brand, w, h, top, bottom, right, base, k).height
        if need <= limit:
            break
    if ad["template"] == "notify":
        ad = dict(ad, rows=rows[:n])
    base = calm_band(base, (M, top, right, int(max(top + 40, min(limit, need)))))
    if ad["template"] == "headline":
        layer = Headline(ad, brand, w, h, top, bottom, right, base, k)
        extra = None
    elif ad["template"] == "notify":
        rows, rh, gap = ad["rows"], int(118 * k), int(18 * k)
        cards = [glass_card(right - M, rh, a, b, k, brand) for a, b in rows]
        head = dict(ad, sub=ad.get("sub"))
        layer = Headline(head, brand, w, h, top + len(rows) * (rh + gap) + 40, bottom, right, base, k)
        extra = ("notify", cards, rh, gap)
    else:  # postit
        fh_ = hand(int(84 * k))
        nl = len(wrap(ad["note"], fh_, int((right - M) * 0.78) - 90))
        note_bottom = top + 40 + nl * fh_.size * 1.02 + 120
        layer = Headline(dict(ad, line=ad.get("answer", ""), sub=None), brand, w, h, note_bottom + 10, bottom, right, base, k * 0.8) if ad.get("answer") else None
        extra = ("postit",)
    phone = ad.get("phone")
    pxy = (ox + phone[0] * pw * s, oy + phone[1] * ph * s) if phone else None

    def frame(t):
        z = 1.0 + 0.05 * (t / DUR) if motion else 1.0   # slow push toward the subject
        fx, fy = ox + ad.get("focus", [0.5, 0.5])[0] * pw * s, oy + ad.get("focus", [0.5, 0.5])[1] * ph * s
        fr = base.resize((round(w * z), round(h * z)), Image.BILINEAR).crop((round(fx * (z - 1)), round(fy * (z - 1)), round(fx * (z - 1)) + w, round(fy * (z - 1)) + h)) if z != 1 else base.copy()
        if extra and extra[0] == "notify":
            _, cards, rh, gap = extra
            y = top + 20
            landed = 0
            for i, c in enumerate(cards):
                ti = t - 0.3 - i * 0.6
                if ti <= 0:
                    continue
                landed += 1
                sh = Image.new("RGBA", fr.size, (0, 0, 0, 0))
                shake = 9 * math.sin(ti * 60) * max(0.0, 1 - ti / 0.25)
                yy = y + i * (rh + gap) + (1 - ease(ti / 0.28)) * -80
                sh.alpha_composite(c, (int(M + shake), int(yy)))
                shadow = sh.filter(ImageFilter.GaussianBlur(14))
                fr.alpha_composite(Image.eval(shadow, lambda v: v // 3))
                fr.alpha_composite(sh)
                if pxy:  # the phone in the photo lights up with each call
                    g = max(0.0, 1 - ti / 0.6)
                    if g > 0:
                        gl = Image.new("RGBA", fr.size, (0, 0, 0, 0))
                        r = 70 * z
                        gx, gy = (pxy[0] - fx) * z + fx, (pxy[1] - fy) * z + fy
                        ImageDraw.Draw(gl).ellipse([gx - r, gy - r, gx + r, gy + r], fill=(160, 220, 255, int(150 * g)))
                        fr.alpha_composite(gl.filter(ImageFilter.GaussianBlur(28)))
            layer.draw(fr, t - (0.3 + len(cards) * 0.6) if motion else 99)
        elif extra and extra[0] == "postit":
            note_w = int((right - M) * 0.78)
            fh = hand(int(84 * k))
            lines = wrap(ad["note"], fh, note_w - 90)
            note_h = int(len(lines) * fh.size * 1.02 + 120)
            note = Image.new("RGBA", (note_w, note_h), (0, 0, 0, 0))
            nd = ImageDraw.Draw(note)
            nd.rectangle([0, 0, note_w, note_h], fill=(255, 226, 92, 255))
            nd.rectangle([0, note_h - 26, note_w, note_h], fill=(240, 205, 70, 255))  # a curled bottom edge
            yy = 50
            for ln in lines:
                nd.text((45, yy), ln, font=fh, fill=(30, 34, 44, 255))
                yy += fh.size * 1.02
            ang = -4
            tn = t - 0.3 if motion else 99
            sc = spring(tn, 0.3, 0.75, 1.04) if motion else 1.0
            rot = note.rotate(ang, expand=True, resample=Image.BICUBIC)
            sdw = Image.new("RGBA", rot.size, (0, 0, 0, 0))
            sdw.putalpha(rot.getchannel("A").point(lambda v: v // 3))
            cx, cy = w / 2, top + 40 + rot.height / 2
            if tn > 0:
                put(fr, sdw.filter(ImageFilter.GaussianBlur(16)), cx + 14, cy + 22, sc, min(1.0, tn / 0.15))
                put(fr, rot, cx, cy, sc, min(1.0, tn / 0.15))
                tp = Image.new("RGBA", (200, 58), (255, 255, 250, 140)).rotate(3, expand=True)
                put(fr, tp, cx, cy - rot.height / 2 + 6, sc, min(1.0, tn / 0.15))
            if layer:
                layer.draw(fr, t - 1.6 if motion else 99)
        else:
            layer.draw(fr, t if motion else 99)
        return fr
    return frame


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    motion = "--motion" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    for ad in spec["ads"]:
        if only and ad["id"] != only:
            continue
        for size in ("feed", "story"):
            tag = "4x5" if size == "feed" else "9x16"
            fn = render(ad, spec["brand"], size, False)
            fn(DUR).convert("RGB").save(out / f"{ad['id']}-{tag}.png", optimize=True)
            print(out / f"{ad['id']}-{tag}.png")
            if motion:
                w, h = SIZES[size][:2]
                fm = render(ad, spec["brand"], size, True)
                p = out / f"{ad['id']}-{tag}.mp4"
                ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(p)], stdin=subprocess.PIPE)
                for i in range(int(DUR * FPS)):
                    ff.stdin.write(fm(i / FPS).convert("RGB").tobytes())
                ff.stdin.close()
                ff.wait()
                print(p)


if __name__ == "__main__":
    main()
