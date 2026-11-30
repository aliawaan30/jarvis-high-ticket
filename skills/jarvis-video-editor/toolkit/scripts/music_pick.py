#!/usr/bin/env python3
"""Pick the song for a job: one from the music library that no other video has used.

Usage:
  python3 scripts/music_pick.py --list                      moods, and how many unused songs each has
  python3 scripts/music_pick.py <job> --mood "Dark Vibe"    pick an unused song in that mood
  python3 scripts/music_pick.py <job> --mood Badass --swap  didn't suit? free it and pick another
  python3 scripts/music_pick.py <job> --track <file>        use this exact file (your own song)

Where songs come from: music/<Mood>/... only. Every file there must be one the creator holds a
licence for (their own, a paid library such as Epidemic Sound or Artlist, or a royalty-free source
whose licence allows ads). Never a ripped commercial song: ad platforms reject or mute it, and it is
a copyright risk for the creator and their clients. An empty library is fine: the edit ships with
no song (sound effects stay) and the creator adds a song inside Instagram or TikTok when posting.

What it does: picks at random from the songs in that mood that are long enough and unused, copies
the song to projects/<job>/audio/, sets "music" in edit.json and writes the pick to music/used.json
so no later video gets the same song. Then run music_fit.py so the drop lands on the hook cut.
"""
import argparse
import datetime
import hashlib
import json
import random
import re
import shutil
import subprocess
import sys

from reel_common import ROOT, duration, job_dir

LIB = ROOT / "music"
USED = LIB / "used.json"
AUDIO = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}
PLAIN = {".mp3", ".wav", ".flac"}  # read as-is by every tool; anything else is converted to mp3


def key(name):
    """One song, one key: the file name without its extension, lowercased, punctuation dropped."""
    return re.sub(r"[^a-z0-9]+", " ", name.rsplit(".", 1)[0].lower()).strip()


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def library():
    """{mood: {song key: {"name", "path" or None, "id" or None}}} from the licensed songs in music/<Mood>/."""
    moods = {}
    if LIB.is_dir():
        for f in sorted(LIB.rglob("*")):
            if f.is_file() and f.suffix.lower() in AUDIO and not f.name.startswith("."):
                rel = f.relative_to(LIB)
                mood = rel.parts[0] if len(rel.parts) > 1 else "Unsorted"
                moods.setdefault(mood, {})[key(f.name)] = {"name": f.name, "path": f, "id": None}
    return moods


def load_used():
    return json.loads(USED.read_text()) if USED.exists() else []


def find_mood(moods, want):
    for m in moods:
        if m.lower() == want.lower():
            return m
    close = [m for m in moods if want.lower() in m.lower()]
    if len(close) == 1:
        return close[0]
    sys.exit(f'no mood "{want}". Moods: {", ".join(sorted(moods))}')


def needed(job):
    """Seconds of music the job needs: the cut's length once it exists, else the planned cuts."""
    tl = job / "transcript" / "timeline.json"
    if tl.exists():
        return float(json.loads(tl.read_text())["duration"])
    edit = json.loads((job / "edit.json").read_text())
    return sum(c["out"] - c["in"] for c in edit.get("cuts", []))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("job", nargs="?")
    ap.add_argument("--mood")
    ap.add_argument("--track")
    ap.add_argument("--swap", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    moods = library()
    used = load_used()
    taken = {u["key"] for u in used} | {u["sha256"] for u in used}

    if a.list or not a.job:
        if not moods:
            sys.exit("the music library is empty: put licensed songs in music/<Mood>/, or ship without a song")
        for m in sorted(moods):
            free = [s for k, s in moods[m].items() if k not in taken]
            print(f"{m:26s} {len(free):3d} unused of {len(moods[m])}")
        print(f"\nused so far: {len(used)}" + "".join(f"\n  {u['date']}  {u['job']:32s} {u['name']}" for u in used[-12:]))
        return

    job = job_dir(a.job)
    edit_path = job / "edit.json"
    edit = json.loads(edit_path.read_text())
    mine = [u for u in used if u["job"] == job.name]
    if mine and not (a.swap or a.track):
        sys.exit(f'{job.name} already has "{mine[-1]["name"]}". Add --swap to pick a different one.')
    need = needed(job) + 12  # room to move the start so the drop can sit on the hook cut

    if a.track:
        src = (ROOT / a.track) if not a.track.startswith("/") else type(ROOT)(a.track)
        if not src.is_file():
            sys.exit(f"no file at {src}")
        other = [u for u in used if u["job"] != job.name and (u["key"] == key(src.name) or u["sha256"] == sha(src))]
        if other:
            sys.exit(f'"{src.name}" was already used on {other[0]["job"]}. Every video gets its own song.')
        mood, chosen = "own", src
    else:
        if not a.mood:
            sys.exit('say which mood: --mood "<name>" (see --list)')
        mood = find_mood(moods, a.mood)
        skip = taken | {u["key"] for u in mine}
        pool = [s for k, s in moods[mood].items() if k not in skip]
        random.shuffle(pool)
        pool.sort(key=lambda s: s["path"] is None)  # songs already on disk first: no download needed
        chosen = None
        for song in pool[:8]:
            path = song["path"]
            if path is None:
                print(f"  could not download: {song['name']}", file=sys.stderr)
                continue
            if sha(path) in taken:
                continue
            if duration(path) < need:
                print(f"  too short ({duration(path):.0f}s, need {need:.0f}s): {song['name']}", file=sys.stderr)
                continue
            chosen = path
            break
        if chosen is None:
            sys.exit(f'no usable unused song in "{mood}" ({len(pool)} unused). Try another mood, or if none fit '
                     f"failed, add licensed songs to music/{mood}/ or ship without a song.")

    (job / "audio").mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", chosen.stem.lower()).strip("-")[:60]
    if chosen.suffix.lower() in PLAIN:
        out = job / "audio" / f"{slug}{chosen.suffix.lower()}"
        shutil.copyfile(chosen, out)
    else:
        out = job / "audio" / f"{slug}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(chosen), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", str(out)], check=True)

    old = (edit.get("music") or {}).get("file")
    edit["music"] = {"file": f"audio/{out.name}"}
    edit_path.write_text(json.dumps(edit, indent=1, ensure_ascii=False))
    if old and old != edit["music"]["file"] and (job / old).is_file():
        (job / old).unlink()
    (job / "graphics-build" / "music-fit.json").unlink(missing_ok=True)

    used = [u for u in used if u["job"] != job.name]  # a swapped-out song goes back in the pool
    used.append({"date": datetime.date.today().isoformat(), "job": job.name, "mood": mood, "name": chosen.name,
                 "key": key(chosen.name), "sha256": sha(chosen)})
    LIB.mkdir(exist_ok=True)
    USED.write_text(json.dumps(used, indent=1, ensure_ascii=False))
    print(f'{job.name}: "{chosen.name}" ({mood}, {duration(out):.0f}s) -> {edit["music"]["file"]}')
    print(f"next: python3 scripts/music_fit.py {job.name} projects/{job.name}/audio/{out.name}")


if __name__ == "__main__":
    main()
