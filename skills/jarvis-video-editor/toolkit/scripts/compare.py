#!/usr/bin/env python3
"""Side-by-side of two drafts for Blake: old on the left, new on the right, the new one's sound.

Usage: python3 scripts/compare.py <job> <old.mp4> <new.mp4> [--secs 25]

Both play from 0 for --secs (default: the shorter of the two), labelled along the bottom edge only
(nothing is added to either picture). Writes outputs/compare-<old>-vs-<new>.mp4 and prints its path.
"""
import subprocess
import sys
from pathlib import Path

from reel_common import duration, job_dir, pil_font


def main():
    args = sys.argv[1:]
    job = job_dir(args[0])
    old, new = [p if Path(p).is_absolute() else job / "outputs" / p for p in args[1:3]]
    secs = float(args[args.index("--secs") + 1]) if "--secs" in args else min(duration(old), duration(new))
    out = job / "outputs" / f"compare-{Path(old).stem}-vs-{Path(new).stem}.mp4"
    from PIL import Image, ImageDraw, ImageFont  # this ffmpeg build has no drawtext: the labels are a PNG strip
    strip = Image.new("RGB", (1080, 50), (14, 14, 19))
    d, f = ImageDraw.Draw(strip), pil_font("ui-bold", 26, "/System/Library/Fonts/HelveticaNeue.ttc", 1)
    d.text((270, 25), "BEFORE  " + Path(old).stem, font=f, fill=(170, 170, 180), anchor="mm")
    d.text((810, 25), "AFTER  " + Path(new).stem, font=f, fill=(50, 208, 159), anchor="mm")
    lab = out.with_suffix(".labels.png")
    strip.save(lab)
    fc = "[0:v]scale=540:960[a];[1:v]scale=540:960[b];[a][b]hstack=inputs=2[h];[h][2:v]vstack=inputs=2[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", f"{secs:.2f}", "-i", str(old), "-t", f"{secs:.2f}", "-i", str(new), "-loop", "1", "-framerate", "30", "-t", f"{secs:.2f}", "-i", str(lab), "-filter_complex", fc,
                    "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
