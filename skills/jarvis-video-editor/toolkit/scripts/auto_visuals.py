#!/usr/bin/env python3
"""Auto visuals: numbers count up and strong words pop as they're spoken, placed from the transcript.

usage: python3 scripts/auto_visuals.py <job> [--dry]

Run after reel_cut.py (and ad_layers.py for ads), before pil_graphics.py. Reads the preset's `auto_visuals`
block: which kinds (numbers, words), the minimum gap between visuals, and how long each stays up. Numbers
are found as digits ("$5,000", "30", "50%") or spoken ("thirty", "ten thousand dollars") and shown as
digits counting up. Words come from a short list of words that carry a point. Never over the hook title,
the end card, another visual, or the first second. Re-running replaces only the auto visuals.
"""
import json
import re
import sys

from reel_common import job_dir, load_style, src_words

UNITS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * (i + 2) for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split())}
SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000, "k": 1000, "grand": 1000}
POP = set("""free never every always first only instantly automatically booked missed guaranteed nobody
everyone double triple overnight forever biggest fastest""".split())


def bare(w):
    return re.sub(r"[^a-z0-9$%,.]", "", w.lower()).strip(".,")


def spoken_number(ws, i):
    """Parse a spoken number starting at word i. Returns (value, words used) or (None, 0)."""
    total, cur, n = 0, 0, 0
    while i + n < len(ws):
        w = bare(ws[i + n]["word"]).replace(",", "")
        if w in UNITS:
            cur += UNITS[w]
        elif w in TENS:
            cur += TENS[w]
        elif w in SCALES and (cur or total or n):
            if SCALES[w] == 100:
                cur = max(cur, 1) * 100
            else:
                total += max(cur, 1) * SCALES[w]
                cur = 0
        elif w == "and" and n and i + n + 1 < len(ws) and bare(ws[i + n + 1]["word"]) in {**UNITS, **TENS}:
            pass
        else:
            break
        n += 1
    val = total + cur
    return (val, n) if n and val >= 2 else (None, 0)


UNITS_AFTER = {"years", "year", "months", "days", "hours", "clients", "customers", "calls", "people", "jobs", "leads",
               "times", "x", "minutes", "weeks", "projects", "reviews", "deals", "sales", "per", "a"}


def label(ws, j):
    """The small tag under a number: the unit that follows it ('years', 'clients', 'per month')."""
    if j >= len(ws):
        return None
    w1 = bare(ws[j]["word"]).strip(".,")
    if w1 in ("per", "a") and j + 1 < len(ws):
        w2 = bare(ws[j + 1]["word"]).strip(".,")
        return f"PER {w2.upper()}" if w2 in ("month", "year", "week", "day", "hour", "client") else None
    return w1.upper() if w1 in UNITS_AFTER else None


def fmt(val, money, pct):
    s = f"{val:,}"
    return ("$" + s if money else s) + ("%" if pct else "")


def join_split(ws):
    """'$70' ',000' -> '$70,000' (older transcripts keep Whisper's split)."""
    out = []
    for w in ws:
        if out and re.match(r"^[,.]\d", w["word"]) and re.search(r"\d$", out[-1]["word"]):
            out[-1] = dict(out[-1], word=out[-1]["word"] + w["word"], end=w["end"])
        else:
            out.append(w)
    return out


def digits(t):
    return re.sub(r"\D", "", t)


def find_numbers(ws):
    ws = join_split(ws)
    out, i = [], 0
    while i < len(ws):
        w = ws[i]["word"]
        b = bare(w)
        m = re.fullmatch(r"(\$?)(\d[\d,]*(?:\.\d+)?)(k|%)?", b)
        if m:
            v = m.group(2)
            text = (m.group(1) or "") + v + ("K" if m.group(3) == "k" else (m.group(3) or ""))
            nxt = bare(ws[i + 1]["word"]) if i + 1 < len(ws) else ""
            nxt2 = bare(ws[i + 2]["word"]) if i + 2 < len(ws) else ""
            used = 1
            if nxt in ("dollars", "bucks") and "$" not in text:
                text, used = "$" + text, 2
            elif nxt == "percent" or (nxt == "per" and nxt2 == "cent"):
                text, used = text + "%", 2 if nxt == "percent" else 3
            nxt_raw = ws[i + 1]["word"] if i + 1 < len(ws) else ""
            if re.match(r"^[,.]?\d", nxt_raw):
                i += 1   # still split after joining: never show part of a number
                continue
            if digits(text) != digits(m.group(2)):
                i += 1   # what would show doesn't match what was said: show nothing
                continue
            if re.sub(r"\D", "", v) not in ("1", "0"):
                out.append((i, text, label(ws, i + used)))
            i += used
            continue
        val, n = spoken_number(ws, i)
        if val:
            after = bare(ws[i + n]["word"]) if i + n < len(ws) else ""
            money, pct = after in ("dollars", "bucks", "grand"), after == "percent"
            out.append((i, fmt(val, money, pct), label(ws, i + n + (1 if money or pct else 0))))
            i += n
            continue
        i += 1
    return out


def main():
    job = job_dir(sys.argv[1])
    raw = json.loads((job / "edit.json").read_text())
    style = load_style(raw.get("style", "premium"), raw.get("taste"), raw.get("preset"))
    av = style.get("auto_visuals")
    if not av or not raw.get("cuts"):
        print(f"no auto visuals for the {style['preset']} preset")
        return
    ws = [dict(x, word=x.get("word", x.get("w", ""))) for x in (src_words(job, raw["cuts"][0]["src"]) or [])]
    # every spoken word that survives the cut, with its time on the output timeline
    ws = join_split(ws)
    timeline, t0 = [], 0.0
    for c in raw["cuts"]:
        for w in ws:
            if c["in"] - 0.02 <= w["start"] and w["end"] <= c["out"] + 0.02:
                timeline.append(dict(w, at=round(t0 + w["start"] - c["in"], 3)))
        t0 += c["out"] - c["in"]
    total = t0
    keep = [g for g in raw.get("graphics", []) if not g.get("auto")]
    busy = [(g["at"] - av["gap_s"], g["at"] + g["dur"] + av["gap_s"]) for g in keep]
    picks = []
    if "numbers" in av["kinds"]:
        picks += [(timeline[i]["at"], "num", text, tag) for i, text, tag in find_numbers(timeline)]
    if "words" in av["kinds"]:
        picks += [(w["at"], "word", bare(w["word"]).upper().strip(".,"), None) for w in timeline if bare(w["word"]).strip(".,") in POP]
    picks.sort(key=lambda p: (p[0], p[1] != "num"))
    added, last = [], -99.0
    for at, kind, text, tag in picks:
        start = max(0.0, at - av.get("lead_s", 0.08))
        end = start + av["dur_s"]
        if start < 1.0 or end > total - 0.3 or start - last < av["every_s"]:
            continue
        if any(a < end and start < b for a, b in busy):
            continue
        g = {"id": f"auto-{len(added) + 1}", "kind": "bignum", "auto": True, "at": round(start, 2),
             "dur": av["dur_s"], "params": {"text": text, "cy": av.get("cy", 1150)}}  # chest height, never over the face
        if kind == "num" and re.search(r"\d", text):
            g["params"]["count"] = True
        if tag:
            g["params"]["tag"] = tag
        added.append(g)
        busy.append((start - av["gap_s"], end + av["gap_s"]))
        last = start
    raw["graphics"] = sorted(keep + added, key=lambda g: g["at"])
    for g in added:
        print(f"{g['id']:8} {g['at']:6.2f}s  {g['params']['text']} {g['params'].get('tag') or ''}")
    print(f"{len(added)} auto visuals ({style['preset']}: {', '.join(av['kinds'])}, at most one per {av['every_s']}s)")
    if "--dry" not in sys.argv:
        (job / "edit.json").write_text(json.dumps(raw, indent=1))


if __name__ == "__main__":
    main()
