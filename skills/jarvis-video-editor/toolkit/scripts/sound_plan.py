#!/usr/bin/env python3
"""Stage 4a — plan the sound effects from what is actually on screen (premium v2, 2026-11-11).

Usage: python3 scripts/sound_plan.py <job>      (after reel_cut.py and reel_captions.py, before reel_assemble.py)

Every cue is tied to something the viewer sees, never to a bare moment (Blake J-35: dense, purposeful
SFX are "a point of difference"; research 10 Nov: ~8 cues in 18s reads as designed, a sound on nothing
reads as generic):
  1. hook -> body turn   the riser crests on that cut frame and a soft impact lands on it
  2. big punch-ins       timeline cuts[].pushes: a short whoosh as the camera snaps in
  3. hard punch cuts     a cut that goes wide -> tight: a soft click / whoosh
  4. pop-ins             a `shot` graphic's entrance is handled by reel_assemble (style sfx_for_kind)
  5. keyword hits        the green word of a caption landing: a pop / ping / key-press
Placed in that order under the style's budget (audio.max_sfx_per_10s, audio.sfx_min_gap_s), sounds
rotated per pool so none carries the edit. Writes edit.json "sfx" (hand-written cues, the ones without
"auto": true, are kept) with each cue's "event" so qa_gate can check it ('sfx on visible events').
"""
import json
import sys
import zlib

from reel_common import ROOT, job_dir, load_edit

POOLS = {"push": ["whoosh-short", "whoosh"], "cut": ["click-soft", "click", "key-press"], "key": ["pop", "ping", "click-soft", "key-press"]}


def main():
    job = job_dir(sys.argv[1])
    edit, style = load_edit(job)
    aud = style["audio"]
    tl = json.loads((job / "transcript" / "timeline.json").read_text())
    units = json.loads((job / "graphics-build" / "captions.json").read_text())["units"]
    total, cuts, ecuts = tl["duration"], tl["cuts"], edit["cuts"]
    level = aud.get("sfx", "full")  # off | light | full, set by the taste / preset
    if level == "off":
        raw = json.loads((job / "edit.json").read_text())
        raw["sfx"] = [c for c in raw.get("sfx", []) if not c.get("auto")]
        (job / "edit.json").write_text(json.dumps(raw, indent=1))
        print(f"sound effects off for the {style['preset']} preset ({len(raw['sfx'])} hand-placed cues kept)")
        return
    per10, gap = aud["max_sfx_per_10s"], aud.get("sfx_min_gap_s", 1.2)
    # A different palette per job (qa_gate 'sfx rotated' fails two jobs with the same set of sounds):
    # each job drops one sound from the cut pool and one from the keyword pool and picks its impact;
    # the seed walks on until the set matches no other job's.
    log = ROOT / "assets" / "sfx" / "palettes.json"
    others = [set(p) for j, p in (json.loads(log.read_text()) if log.exists() else {}).items() if j != job.name]
    seed = zlib.crc32(job.name.encode())
    for bump in range(40):
        sd = seed + bump
        pools = {}
        for k, v in aud.get("sfx_event_pools", POOLS).items():
            v = v[sd % len(v):] + v[:sd % len(v)]
            pools[k] = v[:-1] if len(v) > 2 else v
        impact = ["impact-bass-1", "impact-bass-2"][(sd // 7) % 2]
        if {n for v in pools.values() for n in v} | {impact, "riser"} not in others:
            break
    used = {k: 0 for k in pools}
    cues = [c for c in edit.get("sfx", []) if not c.get("auto")]
    kept_t = [c.get("at", c.get("peak_at")) for c in cues]
    for g in edit.get("graphics", []):   # reel_assemble gives each visual its own sound (style sfx_for_kind) and beats
        kept_t += [g["at"]] + [g["at"] + b["t"] for b in g.get("beats", [])]
    span = [(g["at"] - 0.2, g["at"] + g["dur"]) for g in edit.get("graphics", [])]

    def room(t):
        if any(abs(t - x) < gap for x in kept_t):
            return False
        return all(sum(1 for x in kept_t + [t] if w <= x < w + 10) <= per10 for w in range(0, int(total) + 1))  # the gate's own windows

    def add(t, pool, event, why, **extra):
        if event in ("keyword", "cut") and any(a <= t <= b for a, b in span):   # the visual is the event here
            return False
        if not 0.0 <= t < total - 0.3 or not room(t):
            return False
        # the least-used sound in the pool, rotation order on a tie: no one sound carries the edit
        count = lambda n: sum(1 for c in cues if c["name"] == n)
        order = pools[pool][used[pool] % len(pools[pool]):] + pools[pool][:used[pool] % len(pools[pool])]
        name = min(order, key=count)
        used[pool] += 1
        cues.append({"at": round(t, 3), "name": name, "why": why, "event": event, "auto": True, **extra})
        kept_t.append(t)
        return True

    turn = next((cuts[k]["start"] for k in range(1, len(cuts)) if ecuts[k - 1].get("role") == "hook" and ecuts[k].get("role") != "hook"), None)
    if turn is not None and not any("peak_at" in c for c in cues):
        cues.append({"peak_at": round(turn, 3), "name": "riser", "db": -16, "why": "riser crests on the hook->body cut", "event": "turn", "auto": True})
        cues.append({"at": round(turn, 3), "name": impact, "db": aud["sfx_db"].get(impact, -20) - 6, "why": "soft hit on the hook->body cut", "event": "turn", "auto": True})
        kept_t.append(turn)
    for c in cuts:
        for t in c.get("pushes", []):
            add(t, "push", "push", f"big punch-in in {c['id']}")
    for k in range(1, len(cuts) if level == "full" else 0):  # light: only the hook turn and big punch-ins
        if cuts[k]["layout"] == "tight" and cuts[k - 1]["layout"] != "tight":
            add(cuts[k]["start"], "cut", "cut", f"punch cut {cuts[k]['id']}")
    for u in units if level == "full" else []:
        for w in u.get("words", []):
            if w["hero"]:
                add(w["t"], "key", "keyword", f"'{w['w']}' lands")
    cues.sort(key=lambda c: c.get("at", c.get("peak_at")))
    raw = json.loads((job / "edit.json").read_text())  # load_edit() resolves times in place: write only our key back
    raw["sfx"] = cues
    (job / "edit.json").write_text(json.dumps(raw, indent=1))
    n = len(cues)
    print(f"{n} cues in {total:.1f}s ({n / total * 18:.1f} per 18s): " + ", ".join(f"{k} {sum(1 for c in cues if c.get('event') == k)}" for k in ("turn", "push", "cut", "keyword")))
    for c in cues:
        print(f"  {c.get('at', c.get('peak_at')):6.2f}  {c['name']:<14} {c['why']}")


if __name__ == "__main__":
    main()
