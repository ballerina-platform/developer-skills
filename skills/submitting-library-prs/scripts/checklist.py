#!/usr/bin/env python3
"""Fill the checklist of a PR template.

Usage:
  checklist.py <template.md> --list                 list checklist items
  checklist.py <template.md> <decisions.json>       print the filled body, report on stderr

decisions.json: [{"match": "<substring of the item>", "state": "done" | "na" | "open",
                  "reason": "<required for na>"}]
done -> `- [x] item`; na -> `- [ ] ~~item~~ N/A: reason`; open -> unchanged.
Items without a decision stay unchanged and are reported as open.
Standard library only.
"""
import json
import re
import sys

ITEM = re.compile(r"^(?P<indent>\s*)(?P<bullet>[-*])\s+\[(?P<box>[ xX])\]\s+(?P<text>.*?)\s*$")


def items(text):
    return [(i, m) for i, ln in enumerate(text.split("\n")) if (m := ITEM.match(ln))]


def apply(text, decisions):
    lines = text.split("\n")
    report = {"done": [], "na": [], "open": [], "unmatched_decisions": []}
    used = set()
    for i, m in items(text):
        raw = m.group("text")
        dec = next((d for k, d in enumerate(decisions) if d["match"].lower() in raw.lower()
                    and not used.add(k)), None)
        pre = f"{m.group('indent')}{m.group('bullet')}"
        if dec is None or dec["state"] == "open":
            report["open"].append(raw)
            continue
        if dec["state"] == "done":
            lines[i] = f"{pre} [x] {raw}"
            report["done"].append(raw)
        elif dec["state"] == "na":
            if not dec.get("reason"):
                raise ValueError(f"'na' needs a reason: {dec['match']}")
            lines[i] = f"{pre} [ ] ~~{raw}~~ N/A: {dec['reason']}"
            report["na"].append(raw)
        else:
            raise ValueError(f"bad state {dec['state']!r}")
    for k, d in enumerate(decisions):
        if k not in used:
            report["unmatched_decisions"].append(d["match"])
    return "\n".join(lines), report


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[2] == "--list":
        for _, m in items(open(sys.argv[1]).read()):
            print(m.group("text"))
        sys.exit(0)
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    body, rep = apply(open(sys.argv[1]).read(), json.load(open(sys.argv[2])))
    print(body)
    print(json.dumps(rep, indent=1), file=sys.stderr)
