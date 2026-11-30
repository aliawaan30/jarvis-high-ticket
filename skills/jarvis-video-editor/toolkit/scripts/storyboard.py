#!/usr/bin/env python3
"""Stage 1a — storyboard the edit before anything renders (premium style, added 2026-11-10).

Usage:
  python3 scripts/storyboard.py <job> raw/<clip> --script script.txt   # a scripted video: every line, best take
  python3 scripts/storyboard.py <job> raw/<clip> --picks picks.json    # long-form -> short: the beats you chose

Script mode: each non-empty line of script.txt is one beat. Every attempt at that line in the
transcript is found (word-level fuzzy match); an attempt is a flub if it restarts itself
("we built, we built"), says "sorry / let me say that again / start again", stops short of the
line, or differs from the script by more than a word or two. The LAST clean take wins; when no
take is clean, the closest one is used and flagged.

Picks mode: picks.json is [{"in": s, "out": s, "why": "...", "role": "hook|body|close", "punch": bool?}]
in story order, source seconds, rough is fine. "clause_end": true says a beat that stops before
the full stop still reads complete (the gate then warns instead of failing). This script doesn't pick the story, the agent does
(see the skill's storyboard rules); it snaps, checks and lays it out.

Both modes then:
  - snap every edge to measured silence next to its first/last word (the call-episode build's snap(),
    Blake's #1 note: never clip a word), whole frames;
  - split beats longer than the style's punch rhythm at real pauses and alternate fill / tight,
    so a hard punch-in lands every 3-6s and the tight shot lands on numbers and hero words;
  - plan the subtle sound: riser cresting on the hook->body cut, a soft cue on every second punch;
  - run the read-through gate on the assembled words: a beat that ends mid-sentence, two beats
    using the same source words, a restart left inside a beat, or a beat opening on a reference to
    something cut ("like I said", "that one") is a FAIL or WARN before anything is rendered;
  - write edit.json cuts (kept: style, captions, music, graphics), outputs/storyboard.json and a
    one-page outputs/storyboard.html (frame, line, source timecode, why, flags) for Blake.
Exit 1 if the read-through gate fails.
"""
import difflib
import html
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from reel_common import job_dir, load_style, sdr_source

FLUB_WORDS = ["sorry", "let me say that again", "say that again", "start again", "start that again", "hang on", "one more time", "take two", "from the top"]
PUNCH_SFX = ["click-soft", "whoosh-short", "whoosh", "pop"]  # rotated: no one sound carries the edit (qa_gate 'sfx rotated')
LEANS_ON_CUT = ["like i said", "as i said", "as i mentioned", "like i mentioned", "that one", "this one", "the other one", "same thing", "which is why", "that's why"]


def norm(s):
    return re.sub(r"[^a-z0-9%$']", "", s.lower())


def load_words(job, src):
    data = json.loads((job / "transcript" / f"{Path(src).stem}.json").read_text())
    ws = data.get("word_segments") or [w for s in data["segments"] for w in s.get("words", [])]
    return [{"w": w["word"].strip(), "n": norm(w["word"]), "start": w["start"], "end": min(w["end"], w["start"] + 0.9)}
            for w in ws if "start" in w and norm(w["word"])]


def snap(job, src, ws, a, b, fps):
    """Copied from the call-episode build: move each edge
    into the quietest point next to its first/last word, never into a neighbouring word, whole frames."""
    i = next(i for i, w in enumerate(ws) if w["start"] >= a - 0.05)
    j = max(k for k, w in enumerate(ws) if w["start"] < b)
    prev_mid = (ws[i - 1]["start"] + ws[i - 1]["end"]) / 2 if i else 0.0
    next_mid = (ws[j + 1]["start"] + ws[j + 1]["end"]) / 2 if j + 1 < len(ws) else ws[j]["end"] + 1.0
    lo, hi = max(prev_mid, ws[i]["start"] - 0.35, 0.0), min(next_mid, ws[j]["end"] + 0.6)
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{lo:.3f}", "-t", f"{hi - lo:.3f}", "-i", str(job / src),
                                      "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                     capture_output=True, check=True).stdout, dtype=np.int16).astype(float)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))[::160]   # 30 ms window, 10 ms hop
    t = lo + np.arange(len(rms)) / 100
    thr = max(rms.min() * 2 + 1, np.percentile(rms, 95) * 0.08)

    def quiet(t0, t1, latest):
        idx = np.where((t >= t0) & (t <= t1))[0]
        if not len(idx):
            return None
        q = [k for k in idx if k + 8 <= len(rms) and (rms[k:k + 8] < thr).all()]
        if q:
            return float(t[q[-1]] + 0.01) if latest else float(t[q[0]] + 0.07)
        return float(t[idx[np.argmin(rms[idx])]])

    s = quiet(lo, ws[i]["start"] + 0.04, latest=True)
    e = quiet(ws[j]["end"] - 0.04, hi, latest=False)
    s = max(prev_mid, s if s is not None else ws[i]["start"] - 0.08)
    e = min(next_mid, e if e is not None else ws[j]["end"] + 0.1)
    return round(s, 3), round(s + round((e - s) * fps) / fps, 3), i, j


def restarts(seq):
    """A phrase said twice back to back inside one beat ('you're not actually solving the problem,
    you're not actually solving the problem') — a flub that survived the cut."""
    n = [w["n"] for w in seq]
    for size in (4, 3, 2):
        for k in range(len(n) - 2 * size + 1):
            ends_sentence = any(re.search(r"[.!?]$", w["w"]) for w in seq[k:k + size])  # 'what's the deal size? The deal size is…'
            if n[k:k + size] == n[k + size:k + 2 * size] and not (size == 2 and n[k] == n[k + 1]) and not ends_sentence:
                return " ".join(w["w"] for w in seq[k:k + size])
    return None


def takes_for(line, ws):
    """Every attempt at a script line: windows of the transcript that match it word for word well enough."""
    L = [norm(x) for x in line.split() if norm(x)]
    found = []
    for i in range(len(ws)):
        if ws[i]["n"] not in L[:3]:
            continue
        best = None
        for k in range(max(1, len(L) - 3), len(L) + 4):
            win = [w["n"] for w in ws[i:i + k]]
            r = difflib.SequenceMatcher(None, L, win).ratio()
            if not best or r > best[0]:
                best = (r, i, i + k - 1)
        if best and best[0] >= 0.6:
            found.append(best)
    takes = []  # one per cluster of overlapping windows, the best-matching one
    for r, a, b in sorted(found, key=lambda f: f[1]):
        if takes and a <= takes[-1][2]:
            if r > takes[-1][0]:
                takes[-1] = (r, a, b)
            continue
        takes.append((r, a, b))
    return takes


def flub_reasons(seq, ratio, line_text, nxt=None):
    text = " ".join(w["n"] for w in seq)
    why = []
    if nxt and not re.search(r"[.!?,;:]$", seq[-1]["w"]) and nxt["start"] - seq[-1]["end"] < 0.3:
        why.append(f"runs on into '{nxt['w']}' (abandoned or a different sentence)")
    if ratio < 0.85:
        why.append(f"differs from the script ({ratio:.0%} match)")
    rep = restarts(seq)
    if rep:
        why.append(f"restarts itself ('{rep}')")
    for f in FLUB_WORDS:
        if f" {f} " in f" {text} " and f not in line_text.lower():
            why.append(f"says '{f}'")
    gaps = [b["start"] - a["end"] for a, b in zip(seq, seq[1:])]
    if gaps and max(gaps) > 1.0:
        why.append(f"{max(gaps):.1f}s pause inside the line")
    return why


def split_points(seq, every):
    """Where a beat longer than every[1] seconds splits for a punch-in: a word boundary every[0]-every[1]s
    after the last split, preferring a comma or full stop, then the widest gap. Returns the word
    indexes the new pieces start at. Shorter beats stay whole (the jump cut between beats is the change)."""
    cuts, last, end = [], seq[0]["start"], seq[-1]["end"]
    while end - last > every[1]:
        cand = [k for k in range(1, len(seq)) if every[0] <= seq[k]["start"] - last <= every[1] and end - seq[k]["start"] >= 1.0]
        if not cand:
            break
        # Only at the end of a clause or a real breath: a punch-in that lands mid-phrase reads as a glitch
        # (draft_15, 10 Nov). No clean place inside the window = no split; the next beat's cut is the change.
        clean = [k for k in cand if re.search(r"[.,!?;:]$", seq[k - 1]["w"]) or seq[k]["start"] - seq[k - 1]["end"] >= 0.3]
        if not clean:  # no pause: a new clause still starts on its joining word ('…not really there | because you're…')
            joiner = lambda k: seq[k]["n"] in ("because", "but", "and", "so", "then", "which", "when", "if", "meaning")
            clean = [k for k in cand if joiner(k)] or [k for k in range(1, len(seq)) if 1.5 <= seq[k]["start"] - last < every[0]
                                                         and end - seq[k]["start"] >= 1.5 and joiner(k)][-1:]
        if not clean:
            late = [k for k in range(1, len(seq)) if every[1] < seq[k]["start"] - last <= every[1] + 2.5 and end - seq[k]["start"] >= 1.0
                    and (re.search(r"[.,!?;:]$", seq[k - 1]["w"]) or seq[k]["start"] - seq[k - 1]["end"] >= 0.3)]
            if not late:
                break
            clean = late[:1]
        k = max(clean, key=lambda k: (bool(re.search(r"[.!?]$", seq[k - 1]["w"])), bool(re.search(r"[,;:]$", seq[k - 1]["w"])), seq[k]["start"] - seq[k - 1]["end"]))
        cuts.append(k)
        last = seq[k]["start"]
    return cuts


def is_key(text, hero):
    return bool(re.search(r"[\d$%]", text)) or any(h.lower() in text.lower() for h in hero)


def main():
    args = sys.argv[1:]
    job, src = job_dir(args[0]), args[1]
    ef = job / "edit.json"
    edit = json.loads(ef.read_text()) if ef.exists() else {}
    edit["style"] = edit.get("style") if edit.get("style") == "premium" else "premium"
    style = load_style(edit.get("style", "premium"), edit.get("taste"), edit.get("preset"))
    fps, pace = style["canvas"]["fps"], style["pacing"]
    hero = edit.get("captions", {}).get("hero", [])
    ws = load_words(job, src)

    beats = []
    if "--script" in args:
        sp = Path(args[args.index("--script") + 1])
        if not sp.exists() and (job / sp).exists():
            sp = job / sp   # a path given relative to the job folder
        if not sp.exists():
            sys.exit(f"script not found: {sp} (give it relative to the editor folder or the job folder)")
        lines = [x.strip() for x in sp.read_text().splitlines() if x.strip()]
        for n, line in enumerate(lines, start=1):
            takes = takes_for(line, ws)
            if not takes:
                beats.append({"n": n, "line": line, "missing": True})
                continue
            scored = [(r, a, b, flub_reasons(ws[a:b + 1], r, line, ws[b + 1] if b + 1 < len(ws) else None)) for r, a, b in takes]
            clean = [t for t in scored if not t[3]]
            r, a, b, why = clean[-1] if clean else max(scored, key=lambda t: t[0])
            beats.append({"n": n, "line": line, "a": a, "b": b, "role": "hook" if n == 1 else "body",
                          "why": f"take {scored.index((r, a, b, why)) + 1} of {len(scored)}" + (" (last clean take)" if clean else " (no clean take: closest used)"),
                          "flags": why, "takes": [{"in": ws[x]["start"], "ratio": round(rr, 2), "flubs": f} for rr, x, _, f in scored]})
    else:
        picks = json.loads(Path(args[args.index("--picks") + 1]).read_text())
        for n, p in enumerate(picks, start=1):
            a = next(i for i, w in enumerate(ws) if w["start"] >= p["in"] - 0.05)
            b = max(k for k, w in enumerate(ws) if w["start"] < p["out"])
            beats.append({"n": n, "line": " ".join(w["w"] for w in ws[a:b + 1]), "a": a, "b": b, "role": p.get("role", "body"),
                          "why": p.get("why", ""), "punch": p.get("punch"), "clause_end": p.get("clause_end"), "flags": []})

    # ---- read-through gate, on words, before any render
    gate, used = [], []
    for bt in beats:
        if bt.get("missing"):
            gate.append(("FAIL", bt["n"], f"line not found in the footage: '{bt['line']}'"))
            continue
        seq = ws[bt["a"]:bt["b"] + 1]
        nxt = ws[bt["b"] + 1] if bt["b"] + 1 < len(ws) else None
        if not re.search(r"[.!?]$", seq[-1]["w"]) and nxt and nxt["start"] - seq[-1]["end"] < 0.35:
            gate.append(("WARN" if bt.get("clause_end") else "FAIL", bt["n"], f"ends mid-sentence on '{seq[-1]['w']}' (next word '{nxt['w']}' follows straight on)"
                         + (" — picks.json says the clause is complete" if bt.get("clause_end") else "")))
        prev = ws[bt["a"] - 1] if bt["a"] else None
        if prev and not re.search(r"[.!?,]$", prev["w"]) and seq[0]["start"] - prev["end"] < 0.25:
            gate.append(("WARN", bt["n"], f"starts mid-sentence: '{prev['w']} | {seq[0]['w']}'"))
        opener = " ".join(w["n"] for w in seq[:4])
        for lean in LEANS_ON_CUT:
            if opener.startswith(lean) or f" {lean} " in f" {' '.join(w['n'] for w in seq[:8])} ":
                gate.append(("WARN", bt["n"], f"'{lean}' may point at something that was cut"))
        rep = restarts(seq)
        if rep and "--script" not in args:
            gate.append(("FAIL", bt["n"], f"restart left inside the beat: '{rep}' twice"))
        for f in bt["flags"]:
            gate.append(("WARN", bt["n"], f))
        for m, (a, b) in used:
            if bt["a"] <= b and bt["b"] >= a:
                gate.append(("FAIL", bt["n"], f"uses the same words as beat {m}"))
        used.append((bt["n"], (bt["a"], bt["b"])))

    # ---- snap, split for punch-ins, lay out
    cuts, every = [], pace.get("punch_every_s", [3.0, 6.0])
    for bt in beats:
        if bt.get("missing"):
            continue
        seq = ws[bt["a"]:bt["b"] + 1]
        pieces = [0] + split_points(seq, every) + [len(seq)]
        parts = [seq[x:y] for x, y in zip(pieces, pieces[1:])]
        for q, p in enumerate(parts):
            s, e, _, _ = snap(job, src, ws, p[0]["start"], p[-1]["end"] - 0.01, fps)
            if q and s - cuts[-1]["out"] < 0.25:  # pieces of one beat butt together: no air lost, no word said twice
                mid = round(round((p[0]["start"] + parts[q - 1][-1]["end"]) / 2 * fps) / fps, 3)
                cuts[-1]["out"] = mid
                s = mid
            text = " ".join(w["w"] for w in p)
            cuts.append({"id": f"b{bt['n']:02d}{'abcdefghij'[q]}", "src": src, "in": s, "out": e, "text": text,
                         "_key": is_key(text, hero), "_force": bt.get("punch"), "beat": bt["n"], "role": bt["role"], "why": bt["why"]})
    # Which cuts go tight (a hard punch-in, the style's tight_zoom): the ones holding a number or hero
    # word, then enough others that the framing changes every few seconds — never two tight in a row
    # (two punched shots back to back read as one long one), the hook's first shot always wide.
    tight = [bool(c["_key"]) and c["_force"] is not False for c in cuts]
    for k in range(1, len(cuts)):
        if tight[k] and tight[k - 1]:
            if cuts[k - 1]["_key"] and not cuts[k]["_key"]:
                tight[k] = False
            else:
                tight[k - 1] = False
    for k in range(1, len(cuts)):  # wide runs: alternate
        # ...two tight shots may sit either side of a jump to a new beat (the jump is the change); two
        # wide pieces of one running sentence may not, or nothing moves for both of them
        if not tight[k] and not tight[k - 1] and (k + 1 >= len(cuts) or not tight[k + 1] or (cuts[k + 1]["beat"] != cuts[k]["beat"] and cuts[k - 1]["beat"] == cuts[k]["beat"])) and cuts[k]["_force"] is not False:
            tight[k] = True
    tight[0] = False
    if not style["layouts"].get("punch_cuts", True):  # calm preset: one steady framing, no hard punch-ins
        tight = [False] * len(cuts)
    sfx, t_out, n_t = [], 0.0, 0
    for k, c in enumerate(cuts):
        c["layout"] = "tight" if tight[k] else "fill"
        if tight[k]:  # a soft sound on every second punch-in, never on all of them
            n_t += 1
            if n_t % 2 == 1:
                sfx.append({"at": round(t_out, 3), "name": PUNCH_SFX[(n_t // 2) % len(PUNCH_SFX)], "why": f"punch-in {c['id']}", "auto": True})
        t_out += round((c["out"] - c["in"]) * fps) / fps
        if c["role"] == "hook" and (k + 1 == len(cuts) or cuts[k + 1]["role"] != "hook"):
            sfx.append({"peak_at": round(t_out, 3), "name": "riser", "db": -16, "why": "riser crests on the hook->body cut (Blake 2026-10-22)", "event": "turn", "auto": True})
        for x in ("_key", "_force"):
            c.pop(x)

    for old in edit.get("cuts", []):  # a hand-picked big punch-in (source seconds) survives a re-storyboard
        if old.get("punch") is not None:
            for c in cuts:
                if c["src"] == old["src"] and c["in"] <= old["punch"] < c["out"]:
                    c["punch"] = old["punch"]
    edit["cuts"] = cuts
    edit["sfx"] = sfx
    allowed = style["graphics"]["allowedKinds"]
    gone = [g["id"] for g in edit.get("graphics", []) if g["kind"] not in allowed]
    if gone:  # an older style's cards and banners don't come across: premium has none
        print(f"dropped {len(gone)} graphics this style doesn't allow: {', '.join(gone)}")
    edit["graphics"] = [g for g in edit.get("graphics", []) if g["kind"] in allowed]
    ef.write_text(json.dumps(edit, indent=1))

    # ---- storyboard page
    out = job / "outputs"
    thumbs = out / "storyboard"
    thumbs.mkdir(parents=True, exist_ok=True)
    srcp = sdr_source(job / src)
    rows, t = [], 0.0
    for c in cuts:
        d = round((c["out"] - c["in"]) * fps) / fps
        th = thumbs / f"{c['id']}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(c['in'] + c['out']) / 2:.2f}", "-i", str(srcp), "-frames:v", "1",
                        "-vf", "scale=-2:300" + (",crop=iw/1.12:ih/1.12" if c["layout"] == "tight" else ""), str(th)], check=True)
        rows.append({**c, "t_out": round(t, 2), "dur": round(d, 2)})
        t += d
    status = "FAIL" if any(g[0] == "FAIL" for g in gate) else "PASS"
    (out / "storyboard.json").write_text(json.dumps({"gate": status, "issues": gate, "beats": beats, "cuts": rows, "duration": round(t, 2)}, indent=1))
    read = " ".join(b["line"] for b in beats if not b.get("missing"))
    esc = html.escape
    page = [f"<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Storyboard · {esc(job.name)}</title>",
            "<style>body{font:15px -apple-system,Helvetica,sans-serif;background:#0e0e13;color:#eee;margin:0;padding:16px}"
            "h1{font-size:20px}.gate{padding:8px 12px;border-radius:8px;display:inline-block;margin:6px 0}.PASS{background:#14532d}.FAIL{background:#7f1d1d}"
            ".read{background:#17171f;padding:12px;border-radius:8px;line-height:1.5;max-width:900px}"
            ".row{display:flex;gap:12px;align-items:flex-start;border-bottom:1px solid #222;padding:8px 0}.row img{height:150px;border-radius:6px}"
            ".tc{color:#32d09f;font:12px Menlo,monospace}.why{color:#aaa;font-size:13px}.tight{color:#32d09f;font-weight:700}.iss{color:#fbbf24}</style>",
            f"<h1>Storyboard · {esc(job.name)} · {t:.1f}s · {len(cuts)} cuts · {sum(c['layout'] == 'tight' for c in cuts)} punch-ins</h1>",
            f"<div class='gate {status}'>Read-through gate: {status}</div>",
            "".join(f"<div class=iss>{s} · beat {n}: {esc(m)}</div>" for s, n, m in gate),
            f"<h2>Reads as</h2><div class=read>{esc(read)}</div><h2>Shots</h2>"]
    for r in rows:
        page.append(f"<div class=row><img src='storyboard/{r['id']}.jpg'><div><div class=tc>{r['t_out']:.2f}s (+{r['dur']:.2f}) · source {r['in']:.2f}–{r['out']:.2f} · "
                    f"beat {r['beat']} {r['role']} · <span class='{r['layout']}'>{'PUNCH-IN' if r['layout'] == 'tight' else 'wide'}</span></div>"
                    f"<div>{esc(r['text'])}</div><div class=why>{esc(r['why'])}</div></div></div>")
    (out / "storyboard.html").write_text("\n".join(page))
    print(f"storyboard: {len(beats)} beats -> {len(cuts)} cuts, {t:.1f}s, {sum(c['layout'] == 'tight' for c in cuts)} punch-ins, {len(sfx)} sfx")
    for s, n, m in gate:
        print(f"  {s} beat {n}: {m}")
    print(f"read-through gate: {status}\n{out / 'storyboard.html'}")
    sys.exit(1 if status == "FAIL" else 0)


if __name__ == "__main__":
    main()
