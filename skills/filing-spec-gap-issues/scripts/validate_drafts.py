#!/usr/bin/env python3
"""Validate issue drafts before filing.

Usage: validate_drafts.py <report-dir>
Checks structure, parents, kinds, and that no draft may contain a security finding.
Exit code 1 if any problem is found. Standard library only.
"""
import re
import sys
from pathlib import Path

import drafts

KINDS = {"epic", "section", "bug", "spec-updates", "missing-tests", "minor-gaps", "untested-must"}
RULE_ID = re.compile(r"\b\d+(?:\.\d+)*/[A-Za-z0-9_.:\-]+")
MAX_SUB_ISSUES = 100
PARENT_TIER = {"section": "epic", "leaf": "section"}


def validate(report_dir):
    problems = []
    try:
        ds = drafts.load(report_dir)
    except (ValueError, OSError) as e:
        return [f"cannot load drafts: {e}"]
    if not ds:
        return ["no drafts found in issues/"]
    by_id = {}
    for d in ds:
        m = d["meta"]
        name = d["path"].name
        for k in ("id", "tier", "kind", "title"):
            if not m.get(k):
                problems.append(f"{name}: missing {k}")
        if m.get("id") in by_id:
            problems.append(f"{name}: duplicate id {m.get('id')}")
        by_id[m.get("id")] = d
        if m.get("tier") not in drafts.TIER_ORDER:
            problems.append(f"{name}: bad tier {m.get('tier')!r}")
        if m.get("kind") not in KINDS:
            problems.append(f"{name}: bad kind {m.get('kind')!r}")
        if not d["body"].strip():
            problems.append(f"{name}: empty body")
        if "NON-PUBLIC" in d["body"] or "NON-PUBLIC" in str(m.get("title")):
            problems.append(f"{name}: contains a NON-PUBLIC marker (security content?)")
    titles = {}
    for d in ds:
        t = d["meta"].get("title")
        if t in titles:
            problems.append(f"{d['path'].name}: same title as {titles[t]} ({t!r}); titles must be unique")
        titles[t] = d["path"].name
    kids = {}
    for d in ds:
        kids[d["meta"].get("parent")] = kids.get(d["meta"].get("parent"), 0) + 1
    for pid, n in kids.items():
        if pid and n > MAX_SUB_ISSUES:
            problems.append(f"{pid} would have {n} sub-issues; GitHub allows {MAX_SUB_ISSUES}. Split the area")
    epics = [d for d in ds if d["meta"].get("tier") == "epic"]
    if len(epics) != 1:
        problems.append(f"expected exactly 1 epic, found {len(epics)}")
    for d in ds:
        m = d["meta"]
        tier = m.get("tier")
        if tier in PARENT_TIER:
            parent = by_id.get(m.get("parent"))
            if not parent:
                problems.append(f"{d['path'].name}: parent {m.get('parent')!r} not found")
            elif parent["meta"].get("tier") != PARENT_TIER[tier]:
                problems.append(f"{d['path'].name}: parent must be a {PARENT_TIER[tier]}")
    sec = Path(report_dir, "security.md")
    if sec.exists():
        sec_ids = set(RULE_ID.findall(sec.read_text()))
        for d in ds:
            overlap = sec_ids & set(d["meta"].get("rule_ids") or [])
            if overlap:
                problems.append(f"{d['path'].name}: shares rule ids with security.md "
                                f"({', '.join(sorted(overlap))}); check it carries no security detail")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: validate_drafts.py <report-dir>")
    probs = validate(sys.argv[1])
    for p in probs:
        print("PROBLEM:", p)
    print("OK" if not probs else f"{len(probs)} problem(s)")
    sys.exit(1 if probs else 0)
