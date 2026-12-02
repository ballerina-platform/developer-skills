#!/usr/bin/env python3
"""Build a GitHub pull-request review payload from findings.

Usage:
  build_review.py <diff-file> <findings.json> --commit <head-sha> [--round N]
                  [--event COMMENT|REQUEST_CHANGES] [--overview "text"]

Prints the payload (JSON) on stdout, for:
  gh api repos/<owner>/<repo>/pulls/<n>/reviews --method POST --input <payload.json>
and a report (JSON) on stderr: counts, default event, demoted findings.
Never produces APPROVE. Standard library only.

findings.json: list of
  {"id","severity": high|medium|low|nit, "category", "title", "body",
   "path": str|null, "line": int|null, "start_line": int|null, "side": "RIGHT"|"LEFT",
   "suggestion": str|null, "security": false}
Findings with a path and a line that is inside the diff become inline comments.
Every other finding goes into the single summary comment (review body).
Default event: REQUEST_CHANGES if any finding has category spec-gap or functional,
otherwise COMMENT. A finding with "security": true makes the tool refuse to build.
"""
import argparse
import json
import re
import sys

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
DIFF_GIT = re.compile(r"^diff --git a/(.*) b/(.*)$")
BLOCKING = {"spec-gap", "functional"}
SEV = {"high": "High", "medium": "Medium", "low": "Low", "nit": "Nit"}


def commentable(diff):
    """Return {path: {"RIGHT": {line: hunk}, "LEFT": {line: hunk}}} for lines inside the diff.

    Added and context lines are RIGHT; removed and context lines are LEFT. Deleted files
    are keyed by their old path. The hunk number lets callers check that a multi-line
    range lies in one hunk (GitHub rejects the whole review otherwise).
    """
    res, cur = {}, None
    old = new = old_left = new_left = hunk = 0
    old_path = None
    for ln in diff.split("\n"):
        if old_left > 0 or new_left > 0:
            if ln.startswith("+"):
                res[cur]["RIGHT"][new] = hunk
                new += 1
                new_left -= 1
            elif ln.startswith("-"):
                res[cur]["LEFT"][old] = hunk
                old += 1
                old_left -= 1
            elif ln.startswith("\\"):
                pass
            else:
                res[cur]["RIGHT"][new] = hunk
                res[cur]["LEFT"][old] = hunk
                new += 1
                old += 1
                new_left -= 1
                old_left -= 1
            continue
        m = DIFF_GIT.match(ln)
        if m:
            old_path, cur = m.group(1), m.group(2)
            res.setdefault(cur, {"RIGHT": {}, "LEFT": {}})
            continue
        if cur is not None and ln.startswith("+++ /dev/null"):
            res.pop(cur, None)
            cur = old_path
            res.setdefault(cur, {"RIGHT": {}, "LEFT": {}})
            continue
        h = HUNK.match(ln)
        if h and cur is not None:
            hunk += 1
            old, new = int(h.group(1)), int(h.group(3))
            old_left = int(h.group(2)) if h.group(2) is not None else 1
            new_left = int(h.group(4)) if h.group(4) is not None else 1
    return res


def render_comment(f):
    head = f"**[{SEV.get(f['severity'], f['severity'])}]** {f['title']}"
    body = f"{head}\n\n{f['body']}".rstrip()
    if f.get("suggestion") is not None and f.get("side", "RIGHT") == "RIGHT":
        body += f"\n\n```suggestion\n{f['suggestion']}\n```"
    return body


def build(diff, findings, commit, round_no=1, event=None, overview=None):
    leaks = [f.get("id") for f in findings if f.get("security")]
    if leaks:
        raise ValueError(f"findings {leaks} are marked security: they must never be posted. "
                         "Remove them from findings.json and report them to the user privately.")
    ok = commentable(diff)
    inline, summary, demoted = [], [], []
    for f in findings:
        side = f.get("side") or "RIGHT"
        path, line, start = f.get("path"), f.get("line"), f.get("start_line")
        lines = ok.get(path, {}).get(side, {}) if path else {}
        anchored = bool(path and line and line in lines and (
            not start or (start < line and start in lines and lines[start] == lines[line])))
        if anchored:
            c = {"path": path, "line": line, "side": side, "body": render_comment(f)}
            if start:
                c["start_line"] = start
                c["start_side"] = side
            inline.append(c)
        else:
            if path and line:
                demoted.append({"id": f.get("id"), "reason": f"{path}:{line} is not inside the diff"})
            summary.append(f)
    default_event = "REQUEST_CHANGES" if any(f.get("category") in BLOCKING for f in findings) else "COMMENT"
    chosen = event or default_event
    if chosen not in ("COMMENT", "REQUEST_CHANGES"):
        raise ValueError("event must be COMMENT or REQUEST_CHANGES (this tool never approves)")
    lines = [f"## Review (round {round_no})", ""]
    if overview:
        lines += [overview, ""]
    n_in, n_sum = len(inline), len(summary)
    lines.append(f"{n_in} inline comment(s) and {n_sum} comment(s) below that are not tied to a single line.")
    if summary:
        lines.append("")
        for i, f in enumerate(summary, 1):
            where = f" (`{f['path']}`" + (f":{f['line']}" if f.get("line") else "") + ")" if f.get("path") else ""
            lines.append(f"{i}. **[{SEV.get(f['severity'], f['severity'])}]** {f['title']}{where}\n   {f['body']}")
    payload = {"commit_id": commit, "event": chosen, "body": "\n".join(lines), "comments": inline}
    report = {"inline": n_in, "summary": n_sum, "default_event": default_event, "event": chosen,
              "demoted": demoted}
    return payload, report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("diff")
    ap.add_argument("findings")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--round", type=int, default=1)
    ap.add_argument("--event")
    ap.add_argument("--overview")
    a = ap.parse_args(argv)
    try:
        payload, report = build(open(a.diff).read(), json.load(open(a.findings)), a.commit,
                                a.round, a.event, a.overview)
    except ValueError as e:
        sys.exit(f"STOPPED: {e}")
    print(json.dumps(payload, indent=1))
    print(json.dumps(report, indent=1), file=sys.stderr)


if __name__ == "__main__":
    main()
