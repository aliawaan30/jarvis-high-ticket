#!/usr/bin/env python3
"""Turn an older job's cut list into storyboard picks, so it can be re-cut in the premium style.

Usage: python3 scripts/picks_from_edit.py <job> [--hook N]    (N = how many leading cuts are the hook, default 1)

Backs edit.json up to edit.pre-premium.json (once), writes storyboard/picks.json from the existing
cuts (same takes, same order; cuts that run on in the source are joined into one beat), and prints the
storyboard command to run next. The story stays what it was: only the look changes.
"""
import json
import sys

from reel_common import job_dir


def main():
    args = sys.argv[1:]
    job = job_dir(args[0])
    hook_n = int(args[args.index("--hook") + 1]) if "--hook" in args else 1
    ef = job / "edit.json"
    edit = json.loads(ef.read_text())
    bak = job / "edit.pre-premium.json"
    if not bak.exists():
        bak.write_text(json.dumps(edit, indent=1))
    srcs = {c["src"] for c in edit["cuts"]}
    if len(srcs) != 1:
        sys.exit(f"cuts come from {len(srcs)} clips; storyboard.py takes one clip at a time")
    picks = []
    for k, c in enumerate(edit["cuts"]):
        role = "hook" if k < hook_n else "body"
        if picks and c["in"] - picks[-1]["out"] < 0.3 and c["in"] >= picks[-1]["out"] - 0.05 and picks[-1]["role"] == role:
            picks[-1]["out"] = c["out"]
            continue
        picks.append({"in": round(c["in"] - 0.02, 3), "out": round(c["out"], 3), "role": role, "clause_end": True, "why": c.get("why", c.get("text", ""))[:120]})
    picks[-1]["role"] = "close"
    (job / "storyboard").mkdir(exist_ok=True)
    (job / "storyboard" / "picks.json").write_text(json.dumps(picks, indent=1))
    print(f"{len(edit['cuts'])} cuts -> {len(picks)} beats. Next:\n  python3 scripts/storyboard.py {job.name} {srcs.pop()} --picks projects/{job.name}/storyboard/picks.json")


if __name__ == "__main__":
    main()
