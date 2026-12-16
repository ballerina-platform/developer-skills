#!/usr/bin/env python3
"""Extract Spec rules from a library spec written to the library specification guide.

Usage: extract_rules.py <spec.md> <out-dir>

Writes <out-dir>/rules.json and <out-dir>/areas/<n>.json, and prints a summary.
Rule IDs: <section>/r<n> (numbered rule), <section>/b<n> (top-level bullet),
<section>/<name> (table row, first code token of the first cell),
<section>/s<n> (normative sentence in prose).
Standard library only.
"""
import json
import re
import sys
from pathlib import Path

HEADING = re.compile(r"^(#{2,6})\s+(\d+(?:\.\d+)*)\.\s+(.*?)\s*$")
ANY_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
NUMBERED = re.compile(r"^(\d+)\.\s+(.*)$")
BULLET = re.compile(r"^[-*]\s+(.*)$")
FENCE = re.compile(r"^\s*(```|~~~)")
MUST_RE = re.compile(r"\b(MUST NOT|MUST|SHALL NOT|SHALL|REQUIRED)\b")
SHOULD_RE = re.compile(r"\b(SHOULD NOT|SHOULD|RECOMMENDED)\b")
MAY_RE = re.compile(r"\b(MAY|OPTIONAL)\b")
INFORMATIVE_TITLES = ("overview", "terminology", "references", "description", "introduction")
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def level_of(text):
    if MUST_RE.search(text):
        return "must"
    if SHOULD_RE.search(text):
        return "should"
    if MAY_RE.search(text):
        return "may"
    return "plain"  # present-tense normative statement; counted with MUST


def identifiers(text):
    return sorted(set(re.findall(r"`([^`\s][^`]*)`", text)))


def table_cells(line):
    parts = [c.strip() for c in line.strip().strip("|").split("|")]
    return parts


def is_separator(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", line))


def table_kind(title):
    t = title.lower()
    if "configuration" in t:
        return "config"
    if "error" in t:
        return "error"
    if "compile" in t or "static code" in t or "diagnostic" in t:
        return "diagnostic"
    return "table"


def slug(first_cell):
    """Stable rule-ID name for a table row: the first code token of the first cell."""
    tokens = re.findall(r"`([^`]+)`", first_cell)
    name = tokens[0] if tokens else first_cell
    return re.sub(r"[^\w.:\-]+", "_", name.strip()).strip("_")


def is_list_entry(text):
    """A short numbered item with no sentence is an ordered list entry, not a rule."""
    return "." not in text and len(text.split()) <= 5


def parse(text):
    lines = text.splitlines()
    sections, rules = [], []
    cur = None
    in_fence = False
    rule = None
    pending_blank = False
    consumed = set()
    counters = {}

    def close_rule():
        nonlocal rule
        if rule:
            rule["level"] = level_of(rule["text"])
            rule["identifiers"] = identifiers(rule["text"])
            rules.append(rule)
        rule = None

    for i, line in enumerate(lines, 1):
        if FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING.match(line)
        if m:
            close_rule()
            number, title = m.group(2), m.group(3)
            low = title.lower()
            example = low.startswith("example")
            informative = example or any(low.startswith(t) for t in INFORMATIVE_TITLES)
            if cur:
                cur["line_end"] = i - 1
            cur = {"id": number, "title": title, "level": len(m.group(1)),
                   "line_start": i, "line_end": len(lines),
                   "informative": informative, "example": example}
            sections.append(cur)
            continue
        if ANY_HEADING.match(line):
            close_rule()
            if cur:
                cur["line_end"] = i - 1
            cur = None
            continue
        if cur is None or cur["informative"]:
            continue
        if line.startswith(">"):
            close_rule()
            continue
        nm = NUMBERED.match(line)
        bm = BULLET.match(line)
        if nm and is_list_entry(nm.group(2)):
            close_rule()
            consumed.add(i)
            continue
        if nm or bm:
            close_rule()
            if nm:
                rid, kind, body = f"{cur['id']}/r{nm.group(1)}", "rule", nm.group(2)
            else:
                counters[cur["id"]] = counters.get(cur["id"], 0) + 1
                rid, kind, body = f"{cur['id']}/b{counters[cur['id']]}", "bullet", bm.group(1)
            rule = {"id": rid, "kind": kind, "section": cur["id"], "text": body, "line": i}
            consumed.add(i)
            pending_blank = False
            continue
        if rule:
            if not line.strip():
                pending_blank = True
                continue
            if line.startswith("  ") or (not pending_blank and not line.lstrip().startswith("|")):
                rule["text"] += " " + line.strip()
                consumed.add(i)
                pending_blank = False
                continue
            close_rule()
        if line.lstrip().startswith("|"):
            consumed.add(i)
            if is_separator(line):
                continue
            nxt = lines[i] if i < len(lines) else ""
            if is_separator(nxt):
                continue  # header row
            cells = table_cells(line)
            first = slug(cells[0]) if cells else ""
            if first:
                rules.append({"id": f"{cur['id']}/{first}", "kind": table_kind(cur["title"]),
                              "section": cur["id"], "text": " | ".join(cells), "line": i,
                              "level": level_of(" ".join(cells)),
                              "identifiers": identifiers(line)})
    close_rule()
    # normative sentences in prose (outside numbered rules, bullets and tables)
    for s in sections:
        if s["informative"]:
            continue
        body, in_f = [], False
        for n in range(s["line_start"] + 1, s["line_end"] + 1):
            ln = lines[n - 1]
            if FENCE.match(ln):
                in_f = not in_f
                continue
            if in_f or n in consumed or ln.startswith(">") or not ln.strip():
                continue
            body.append(ln)
        k = 0
        for sent in SENTENCE.split(" ".join(body)):
            if MUST_RE.search(sent) or SHOULD_RE.search(sent) or MAY_RE.search(sent):
                k += 1
                rules.append({"id": f"{s['id']}/s{k}", "kind": "sentence", "section": s["id"],
                              "text": sent.strip(), "line": s["line_start"],
                              "level": level_of(sent), "identifiers": identifiers(sent)})
    informative_tops = {s["id"] for s in sections if s["informative"] and "." not in s["id"]}
    rules = [r for r in rules if r["section"].split(".")[0] not in informative_tops]
    seen = {}
    for r in rules:  # make IDs unique
        n = seen.get(r["id"], 0) + 1
        seen[r["id"]] = n
        if n > 1:
            r["id"] = f"{r['id']}-{n}"
    return sections, rules


def format_check(text, sections, rules):
    headings = [s for s in sections if not s["informative"]]
    reasons = []
    if len(headings) < 3:
        reasons.append("fewer than 3 numbered feature headings")
    if not any(r["kind"] == "rule" for r in rules):
        reasons.append("no numbered Behaviour rules found")
    if "RFC 2119" not in text and "RFC2119" not in text:
        reasons.append("no RFC 2119 notation statement")
    if not re.search(r"^##\s+Contents", text, re.M):
        reasons.append("no Contents section")
    upd = re.search(r"_Updated_:\s*([\d/\-]+)", text)
    return {"guide_format": not reasons, "reasons": reasons,
            "updated": upd.group(1) if upd else None}


def areas(sections, rules, min_rules=20):
    tops = [s for s in sections if "." not in s["id"] and not s["informative"]]
    counts = {s["id"]: 0 for s in tops}
    for r in rules:
        counts[r["section"].split(".")[0]] = counts.get(r["section"].split(".")[0], 0) + 1
    groups, cur, n = [], [], 0
    for s in tops:
        cur.append(s["id"])
        n += counts.get(s["id"], 0)
        if n >= min_rules:
            groups.append(cur)
            cur, n = [], 0
    if cur:
        if groups:
            groups[-1].extend(cur)
        else:
            groups.append(cur)
    titles = {s["id"]: s["title"] for s in tops}
    return [{"index": i + 1, "sections": g, "title": " / ".join(titles[x] for x in g),
             "rules": sum(counts.get(x, 0) for x in g)} for i, g in enumerate(groups)]


def main(argv):
    if len(argv) != 3:
        sys.exit("usage: extract_rules.py <spec.md> <out-dir>")
    spec, out = Path(argv[1]), Path(argv[2])
    text = spec.read_text()
    sections, rules = parse(text)
    fc = format_check(text, sections, rules)
    ar = areas(sections, rules)
    for r in rules:
        r["area"] = next((a["index"] for a in ar if r["section"].split(".")[0] in a["sections"]), None)
        r.update({"verdict": None, "test_status": None, "gaps": []})
    out.mkdir(parents=True, exist_ok=True)
    (out / "areas").mkdir(exist_ok=True)
    (out / "rules.json").write_text(json.dumps(
        {"spec": str(spec), "spec_lines": len(text.splitlines()), "format": fc,
         "areas": ar, "sections": sections, "rules": rules}, indent=1))
    for a in ar:
        (out / "areas" / f"{a['index']}.json").write_text(json.dumps(
            {"area": a, "rules": [r for r in rules if r["area"] == a["index"]]}, indent=1))
    by_level = {}
    for r in rules:
        by_level[r["level"]] = by_level.get(r["level"], 0) + 1
    print(json.dumps({"spec_lines": len(text.splitlines()), "rules": len(rules),
                      "by_level": by_level, "areas": ar, "format": fc}, indent=1))


if __name__ == "__main__":
    main(sys.argv)
