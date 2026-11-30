#!/usr/bin/env python3
"""QA sheet for the word-pop captions: does each word land as it's said, and does it clear the face?

Usage: python3 scripts/pop_sheet.py <job> [draft.mp4] [--n 6]

Picks N caption units spread through the draft (keyword units first) and, for each, shows the frames
0, 1, 2, 4 and 8 after its last word lands, cropped to the face-and-caption band. Read it left to
right: the word should arrive small and soft, overshoot, and sit; nothing may touch the mouth or the
red Instagram zones. Writes outputs/<draft>-pop-sheet.jpg and prints its path. Look at it.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from reel_common import job_dir, load_edit, pil_font


def main():
    args = sys.argv[1:]
    n = int(args[args.index("--n") + 1]) if "--n" in args else 6
    pos = [a for k, a in enumerate(args) if not a.startswith("--") and (k == 0 or args[k - 1] != "--n")]
    job = job_dir(pos[0])
    edit, style = load_edit(job)
    outd = job / "outputs"
    draft = Path(pos[1]) if len(pos) > 1 else sorted(outd.glob("draft_*.mp4"))[-1]
    fps, W, H = style["canvas"]["fps"], style["canvas"]["w"], style["canvas"]["h"]
    units = [u for u in json.loads((job / "graphics-build" / "captions.json").read_text())["units"] if u.get("words")]
    keyed = [u for u in units if any(w["hero"] for w in u["words"])]
    step = max(1, len(units) // n)
    picks = (keyed[::max(1, len(keyed) // (n // 2 or 1))][:n // 2] + units[step // 2::step])[:n]
    picks.sort(key=lambda u: u["t0"])
    offs, y0, y1 = [0, 1, 2, 4, 8], int(H * 0.16), int(H * 0.78)
    tw = 300
    th = int(tw * (y1 - y0) / W)
    sheet = Image.new("RGB", (len(offs) * tw, len(picks) * (th + 26)), (20, 20, 24))
    font = pil_font("ui", 16, "/System/Library/Fonts/HelveticaNeue.ttc")
    with tempfile.TemporaryDirectory() as td:
        for r, u in enumerate(picks):
            land = u["words"][-1]["t"]
            for c, k in enumerate(offs):
                f = Path(td) / "f.png"
                t = land + (k + 0.5) / fps
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.4f}", "-i", str(draft), "-frames:v", "1", str(f)], check=True)
                im = Image.open(f).convert("RGB").crop((0, y0, W, y1)).resize((tw, th))
                sheet.paste(im, (c * tw, r * (th + 26)))
            ImageDraw.Draw(sheet).text((6, r * (th + 26) + th + 3), f"{land:.2f}s  '{u['text']}'  frames +0 +1 +2 +4 +8", fill=(220, 220, 220), font=font)
    out = outd / f"{draft.stem}-pop-sheet.jpg"
    sheet.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    main()
