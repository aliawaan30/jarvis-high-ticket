#!/usr/bin/env python3
"""Feed version: a 4:5 (1080x1350) copy of a finished 9:16 draft, for Facebook Feed.

usage: python3 scripts/feed_45.py <job> [draft_NN.mp4]

Meta recommends 9:16 for Reels, Stories and Instagram Feed video, and 4:5 for Facebook Feed. The crop
keeps the band that holds everything the editor places (Instagram's safe box, y 270 to 1400): the hook
title, the face, the captions and the end card's arrow. No re-edit, no re-mix: the audio is copied.
"""
import subprocess
import sys

from reel_assemble import size_cap
from reel_common import duration, job_dir, load_edit, video_codec

TOP = 270  # the safe box's top edge; 270 + 1350 = 1620 keeps captions and the CTA arrow


def main():
    job = job_dir(sys.argv[1])
    outd = job / "outputs"
    drafts = sorted(outd.glob("draft_*.mp4"))
    src = outd / sys.argv[2] if len(sys.argv) > 2 else (drafts[-1] if drafts else None)
    if not src or not src.exists():
        sys.exit("no draft to crop: run reel_assemble.py first")
    edit, style = load_edit(job)
    out = outd / (src.stem + "-feed45.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"crop=1080:1350:0:{TOP}",
                    *video_codec(style["export"]["video_bitrate"], size_cap(style["export"].get("cap"), duration(src))),
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(out)], check=True)
    print(out)


if __name__ == "__main__":
    main()
