#!/usr/bin/env python3
"""QA contact sheet with Instagram's Reels UI drawn over every frame (premium style, 2026-11-10).

Usage: python3 scripts/ig_sheet.py <job> [draft.mp4]

One frame from the middle of every cut (plus every pop-in), each with the parts of the screen
Instagram covers shaded red: the top bar, the username / caption / audio rows at the bottom, and
the like / comment / share column on the right (style.ig_safe). A caption or screenshot touching
red is hidden on a phone. Writes outputs/<draft>-ig-sheet.jpg and prints its path. Look at it.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from reel_common import job_dir, load_edit, pil_font


def main():
    job = job_dir(sys.argv[1])
    edit, style = load_edit(job)
    outd = job / "outputs"
    draft = Path(sys.argv[2]) if len(sys.argv) > 2 else sorted(outd.glob("draft_*.mp4"))[-1]
    W, H = style["canvas"]["w"], style["canvas"]["h"]
    ig = style.get("ig_safe", {"x0": 65, "x1": 929, "y0": 270, "y1": 1400})
    tl = json.loads((job / "transcript" / "timeline.json").read_text())
    times = [(round((c["start"] + c["end"]) / 2, 2), f"{c['id']} {c['layout']}") for c in tl["cuts"]]
    times += [(round(g["at"] + min(1.0, g["dur"] / 2), 2), f"{g['id']} {g['kind']}") for g in edit.get("graphics", [])]
    times.sort()
    tw, th = 270, 480
    cols = 6
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 28)), (20, 20, 24))
    font = pil_font("ui", 18, "/System/Library/Fonts/HelveticaNeue.ttc")
    with tempfile.TemporaryDirectory() as td:
        for k, (t, label) in enumerate(times):
            f = Path(td) / f"{k}.png"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(draft), "-frames:v", "1", str(f)], check=True)
            im = Image.open(f).convert("RGBA").resize((W, H))
            mask = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(mask)
            red = (230, 40, 40, 90)
            d.rectangle((0, 0, W, ig["y0"]), fill=red)                     # top bar
            d.rectangle((0, ig["y1"], W, H), fill=red)                     # username, caption, audio rows
            d.rectangle((ig["x1"], int(H * 0.45), W, ig["y1"]), fill=red)  # like / comment / share column
            for y in (ig["y0"], ig["y1"]):
                d.line((0, y, W, y), fill=(255, 80, 80, 200), width=3)
            im = Image.alpha_composite(im, mask).convert("RGB").resize((tw, th))
            x, y = (k % cols) * tw, (k // cols) * (th + 28)
            sheet.paste(im, (x, y))
            ImageDraw.Draw(sheet).text((x + 6, y + th + 4), f"{t:.1f}s {label}", fill=(220, 220, 220), font=font)
    out = outd / f"{draft.stem}-ig-sheet.jpg"
    sheet.save(out, quality=85)
    print(out)


if __name__ == "__main__":
    main()
