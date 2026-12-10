#!/usr/bin/env python3
"""PR mode helper: find Spec rules a diff may touch.

Usage: match_diff.py <rules.json> <diff-file>
Matches identifiers (backticked terms in rules, config field names, error types,
diagnostic codes) against changed lines of a unified diff, ignoring common Ballerina
type and literal names, weighting rare identifiers higher, and boosting rules whose
section title words appear in changed file paths. Changes to the Spec itself
(docs/spec/) are not used for matching; they are reported in `spec_files`.
Prints JSON: candidate rules ranked by score. Candidates are hints; the agent must
confirm each by reading the code. Standard library only.
"""
import json
import math
import re
import sys

STOP = {
    "int", "float", "decimal", "string", "boolean", "byte", "json", "xml", "anydata", "any",
    "error", "map", "table", "record", "object", "future", "stream", "typedesc", "handle",
    "true", "false", "nil", "null", "()", "never", "readonly", "isolated", "public", "return",
    "returns", "function", "class", "service", "resource", "remote", "var", "if", "else",
    "string[]", "int[]", "byte[]", "default", "required", "absent", "0", "1", "-1",
}
DIFF_GIT = re.compile(r"^diff --git a/(.*) b/(.*)$")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def parse_diff(diff):
    """Return [{path, deleted, lines}] where lines are changed (added/removed) line texts."""
    files, cur = [], None
    old_left = new_left = 0
    for ln in diff.split("\n"):
        if old_left > 0 or new_left > 0:
            if ln.startswith("+"):
                new_left -= 1
                cur["lines"].append(ln[1:])
            elif ln.startswith("-"):
                old_left -= 1
                cur["lines"].append(ln[1:])
            elif ln.startswith("\\"):
                pass
            else:
                old_left -= 1
                new_left -= 1
            continue
        m = DIFF_GIT.match(ln)
        if m:
            cur = {"path": m.group(2), "deleted": False, "lines": []}
            files.append(cur)
            continue
        if cur is not None and ln.startswith("+++ /dev/null"):
            cur["deleted"] = True
            continue
        h = HUNK.match(ln)
        if h and cur is not None:
            old_left = int(h.group(2)) if h.group(2) is not None else 1
            new_left = int(h.group(4)) if h.group(4) is not None else 1
    return files


def is_spec(path):
    return path.startswith("docs/spec/") or path.endswith("/spec.md")


def match(rules, diff, sections=None):
    files = parse_diff(diff)
    spec_files = [f["path"] for f in files if is_spec(f["path"])]
    code = [f for f in files if not is_spec(f["path"])]
    body = "\n".join(l for f in code for l in f["lines"])
    paths = " ".join(f["path"].lower() for f in code)
    path_words = set(re.findall(r"[a-z0-9]+", paths))
    n = max(len(rules), 1)

    def ids_of(r):
        ids = set(r.get("identifiers", []))
        first = r["id"].split("/", 1)[1] if "/" in r["id"] else ""
        if r["kind"] in ("config", "error", "diagnostic", "table") and first:
            ids.add(first)
        out = {}
        for ident in ids:
            token = re.sub(r"[()\[\]{}\s]+.*$", "", ident)
            if len(token) >= 3 and token.lower() not in STOP:
                out[ident] = token
        return out

    per_rule = [(r, ids_of(r)) for r in rules]
    df = {}
    for _, ids in per_rule:
        for tok in set(ids.values()):
            df[tok] = df.get(tok, 0) + 1
    titles = {s["id"]: s["title"] for s in (sections or [])}
    out = []
    for r, ids in per_rule:
        hits, score = [], 0.0
        for ident, tok in ids.items():
            if re.search(r"(?<![A-Za-z0-9_])" + re.escape(tok) + r"(?![A-Za-z0-9_])", body):
                hits.append(ident)
                score += math.log(1 + n / df[tok])
            elif len(tok) >= 4 and tok.lower() in path_words:
                hits.append(ident + " (path)")
                score += 0.5 * math.log(1 + n / df[tok])
        top = r["section"].split(".")[0]
        words = [w for w in re.findall(r"[a-z]{4,}", (titles.get(r["section"], "") + " " +
                                                      titles.get(top, "")).lower())]
        boost = sum(1 for w in set(words) if w in path_words)
        if hits or boost:
            out.append({"id": r["id"], "kind": r["kind"], "level": r["level"],
                        "score": round(score + 2 * boost, 2), "matched": sorted(hits),
                        "path_words": boost, "text": r["text"][:160]})
    out = [c for c in out if c["matched"]]
    out.sort(key=lambda x: -x["score"])
    return {"files": [f["path"] for f in code], "spec_files": spec_files, "candidates": out}


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: match_diff.py <rules.json> <diff-file>")
    data = json.load(open(sys.argv[1]))
    print(json.dumps(match(data["rules"], open(sys.argv[2]).read(), data.get("sections")), indent=1))
