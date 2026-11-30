#!/usr/bin/env python3
"""Ad layers: put the hook title on the first line and the CTA end card on the last line of a cut job.

usage: python3 scripts/ad_layers.py <job> --hook "Roofers, your phone is losing you jobs" \
           [--hook-hero "phone jobs"] --cta "Tap Apply now" [--cta-hero "apply"] [--cta-sub "Takes 2 minutes"]

Run after reel_cut.py and before pil_graphics.py. Benchmark taste only (blake bans both kinds).
The hook title sits over the first spoken line (2 to 3 s, from 0.00 s). The end card covers the last
spoken line (the CTA), 2 to 3.5 s, to the final frame. Numbers and money in either text are
coloured automatically; --*-hero adds other words (space separated). Re-running replaces the two layers, nothing else.
"""
import argparse
import json
import sys

from reel_common import duration, job_dir, load_style


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("job")
    ap.add_argument("--hook")
    ap.add_argument("--hook-hero", default="")
    ap.add_argument("--cta")
    ap.add_argument("--cta-hero", default="")
    ap.add_argument("--cta-sub")
    a = ap.parse_args()
    job = job_dir(a.job)
    raw = json.loads((job / "edit.json").read_text())
    style = load_style(raw.get("style", "premium"), raw.get("taste"), raw.get("preset"))
    allowed = style["graphics"]["allowedKinds"]
    if "hooktitle" not in allowed or "cta" not in allowed:
        sys.exit(f"the {style['taste']} taste doesn't use hook titles or end cards; use taste benchmark for ads")
    base = job / "outputs" / "base.mp4"
    if not base.exists():
        sys.exit("run reel_cut.py first (the end card is timed from the cut's length)")
    total = duration(base)
    cuts = raw["cuts"]
    starts, t = [], 0.0
    for c in cuts:
        starts.append(t)
        t += c["out"] - c["in"]
    g = [x for x in raw.get("graphics", []) if x.get("id") not in ("ad-hook", "ad-cta")]
    if a.hook:
        cfg = style["graphics"]["hooktitle"]
        first_end = (cuts[0]["out"] - cuts[0]["in"]) if cuts else 2.5
        dur = round(min(cfg["max_s"], max(cfg["min_s"], first_end + 0.2)), 2)
        g.append({"id": "ad-hook", "kind": "hooktitle", "at": 0.0, "dur": dur,
                  "params": {"text": a.hook, "hero": a.hook_hero.split()}})
    if a.cta:
        cfg = style["graphics"]["cta"]
        at = max(total - cfg["max_s"], min(starts[-1] if starts else total - 2.5, total - cfg["min_s"]))
        params = {"text": a.cta, "hero": a.cta_hero.split()}
        if a.cta_sub:
            params["sub"] = a.cta_sub
        g.append({"id": "ad-cta", "kind": "cta", "at": round(at, 2), "dur": round(total - at, 2), "params": params})
    raw["graphics"] = sorted(g, key=lambda x: x.get("at", 0))
    (job / "edit.json").write_text(json.dumps(raw, indent=1))
    for x in raw["graphics"]:
        if x["id"] in ("ad-hook", "ad-cta"):
            print(f"{x['id']:8} {x['kind']:9} {x['at']:6.2f}s for {x['dur']:.2f}s  {x['params']['text']!r}")


if __name__ == "__main__":
    main()
