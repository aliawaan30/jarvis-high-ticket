#!/usr/bin/env python3
"""Fit a music track to a reel's cuts: pick where in the track to start so its drop lands on the
hook->body cut and as many cuts as possible land on a beat (J-160, 25 Oct 2026).

Usage: python3 scripts/music_fit.py <job> <track> [--hook SECONDS]

The hook cut defaults to the edit.json sfx cue whose "why" mentions the hook. Speech cuts are never
moved to suit the music — the track moves instead. A Suno track is generated long (2-3 min, see the
finishing-pass skill) so there are plenty of candidate starts. Writes graphics-build/music-fit.json,
which reel_assemble / a remix script reads as the track's start offset.

Score per candidate start (each beat that could sit on the hook cut):
  2 x drop   — loudness 2s after the beat vs 2s before (a real drop, not just a loud bar)
  1 x onset  — how hard that beat hits
  1 x grid   — share of cuts within ±70 ms of a beat
"""
import json
import sys

import librosa
import numpy as np

from reel_common import job_dir

TOL = 0.07


def main():
    job = job_dir(sys.argv[1])
    track = sys.argv[2]
    edit = json.loads((job / "edit.json").read_text())
    tl = json.loads((job / "transcript" / "timeline.json").read_text())
    if "--hook" in sys.argv:
        hook = float(sys.argv[sys.argv.index("--hook") + 1])
    else:
        cues = [c for c in edit.get("sfx", []) if "hook" in c.get("why", "")]
        if not cues:
            sys.exit("no hook cue in edit.json sfx — pass --hook SECONDS")
        hook = cues[0].get("peak_at", cues[0].get("at"))
    total = tl["duration"]
    cuts = [c["start"] for c in tl["cuts"][1:]]

    y, sr = librosa.load(track, sr=22050, mono=True)
    length = len(y) / sr
    tempo, beat_f = librosa.beat.beat_track(y=y, sr=sr)
    beats = librosa.frames_to_time(beat_f, sr=sr)
    onset = librosa.onset.onset_strength(y=y, sr=sr)
    on_t = librosa.times_like(onset, sr=sr)
    rms = librosa.feature.rms(y=y)[0]
    rms_t = librosa.times_like(rms, sr=sr)

    def mean_rms(a, b):
        m = (rms_t >= a) & (rms_t < b)
        return float(rms[m].mean()) if m.any() else 1e-6

    rows = []
    for b in beats:
        start = b - hook
        if start < 0 or start + total > length:
            continue
        drop = 20 * np.log10(mean_rms(b, b + 2) / max(mean_rms(b - 2, b), 1e-6))
        hit = float(onset[np.argmin(np.abs(on_t - b))])
        grid = np.mean([np.min(np.abs(beats - (start + c))) <= TOL for c in cuts]) if cuts else 0.0
        rows.append({"start": start, "beat": b, "drop_db": drop, "hit": hit, "grid": float(grid)})
    if not rows:
        sys.exit(f"track is {length:.1f}s — too short to cover {total:.1f}s with the hook at {hook:.2f}s")
    hmax = max(r["hit"] for r in rows) or 1.0
    dmax = max(max(r["drop_db"] for r in rows), 1.0)
    for r in rows:
        r["score"] = 2 * max(r["drop_db"], 0) / dmax + r["hit"] / hmax + r["grid"]
    best = max(rows, key=lambda r: r["score"])
    on_beat = [round(c, 2) for c in cuts if np.min(np.abs(beats - (best["start"] + c))) <= TOL]
    out = {"track": str(track), "tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1), "hook_cut": hook,
           "start_in_track_s": round(best["start"], 3), "hook_lands_on_track_s": round(best["beat"], 3),
           "drop_db": round(best["drop_db"], 1), "cuts_on_beat": f"{len(on_beat)}/{len(cuts)}", "on_beat_cuts": on_beat,
           "runner_up_starts": [round(r["start"], 3) for r in sorted(rows, key=lambda r: -r["score"])[1:4]]}
    (job / "graphics-build").mkdir(exist_ok=True)
    (job / "graphics-build" / "music-fit.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
