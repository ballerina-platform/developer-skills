#!/usr/bin/env python3
"""Compute Conformance coverage from rules.json.

Usage: coverage.py <rules.json>
Each rule needs test_status: confirmed | partial | untested | n/a.
Prints a Markdown table (per area), the conforming-rule count (verdict `conforms`
over rules with a verdict other than `not-checkable`) and JSON totals on the last line.
Coverage = confirmed / (rules that are not n/a). MUST group = level must or plain.
Partial rules count as not confirmed.
"""
import json
import sys


def compute(rules):
    def pct(c, t):
        return None if t == 0 else round(100.0 * c / t, 1)

    def tally(rs):
        rs = [r for r in rs if r.get("test_status") != "n/a"]
        must = [r for r in rs if r["level"] in ("must", "plain")]
        checked = [r for r in rs if r.get("verdict") not in (None, "not-checkable")]
        return {
            "checked": len(checked),
            "conforming": sum(r.get("verdict") == "conforms" for r in checked),
            "rules": len(rs),
            "confirmed": sum(r.get("test_status") == "confirmed" for r in rs),
            "partial": sum(r.get("test_status") == "partial" for r in rs),
            "unassessed": sum(r.get("test_status") is None for r in rs),
            "coverage": pct(sum(r.get("test_status") == "confirmed" for r in rs), len(rs)),
            "must_rules": len(must),
            "must_confirmed": sum(r.get("test_status") == "confirmed" for r in must),
            "must_coverage": pct(sum(r.get("test_status") == "confirmed" for r in must), len(must)),
        }

    areas = sorted({r.get("area") for r in rules if r.get("area") is not None})
    return {"total": tally(rules), "areas": {a: tally([r for r in rules if r.get("area") == a]) for a in areas}}


def main(path):
    data = json.load(open(path))
    res = compute(data["rules"])
    print("| Area | Rules | Confirmed | Partial | Coverage | MUST coverage |")
    print("|---|---|---|---|---|---|")
    titles = {a["index"]: a["title"] for a in data.get("areas", [])}
    for a, t in res["areas"].items():
        print(f"| {a}. {titles.get(a, '')} | {t['rules']} | {t['confirmed']} | {t['partial']} | "
              f"{t['coverage']}% | {t['must_coverage']}% |")
    t = res["total"]
    print(f"| **Total** | {t['rules']} | {t['confirmed']} | {t['partial']} | "
          f"**{t['coverage']}%** (target 80%) | **{t['must_coverage']}%** (target 100%) |")
    print(f"\nConforming rules: {t['conforming']} of {t['checked']} checked")
    print(json.dumps(res))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: coverage.py <rules.json>")
    main(sys.argv[1])
