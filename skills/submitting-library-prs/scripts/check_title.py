#!/usr/bin/env python3
"""Validate a PR title (or commit subject) against Conventional Commits as used here.

Usage: check_title.py "<title>"
Prints JSON {ok, errors, warnings}. Exit code 1 when there are errors.
Format: type(scope)!: subject  (scope and ! optional), at most 72 characters,
no trailing period, subject starts lowercase (acronyms and identifiers allowed).
"""
import json
import re
import sys

TYPES = ["feat", "fix", "docs", "test", "refactor", "perf", "build", "ci", "chore"]
PATTERN = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[a-z0-9][a-z0-9._/-]*)\))?(?P<bang>!)?: (?P<subject>\S.*)$")


def check(title):
    errors, warnings = [], []
    m = PATTERN.match(title)
    if not m:
        errors.append("does not match 'type(scope): subject' (scope optional, lowercase type, one space after the colon)")
        return {"ok": False, "errors": errors, "warnings": warnings}
    if m.group("type") not in TYPES:
        errors.append(f"type '{m.group('type')}' is not one of: {', '.join(TYPES)}")
    if len(title) > 72:
        errors.append(f"title is {len(title)} characters; the limit is 72")
    subject = m.group("subject")
    if subject.endswith("."):
        errors.append("subject must not end with a period")
    first = subject.split()[0]
    if first[0].isupper() and not (first.isupper() or any(c.isdigit() for c in first)
                                    or re.search(r"[a-z][A-Z]", first) or "/" in first):
        warnings.append("subject should start lowercase (imperative mood), unless it starts with an acronym or identifier")
    if re.match(r"^(added|fixed|updated|removed|changed|adds|fixes|updates|removes)\b", subject, re.I):
        warnings.append("use the imperative mood ('add', 'fix', 'update'), not past or third person")
    return {"ok": not errors, "errors": errors, "warnings": warnings}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit('usage: check_title.py "<title>"')
    res = check(sys.argv[1])
    print(json.dumps(res, indent=1))
    sys.exit(0 if res["ok"] else 1)
