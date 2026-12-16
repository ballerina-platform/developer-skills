#!/usr/bin/env python3
"""File one tier of issue drafts on GitHub and link them as sub-issues.

Usage:
  file_issues.py <report-dir> --tier epic|section|leaf --epic-repo OWNER/REPO --repo OWNER/REPO
                 [--labels a,b] [--epic-labels a,b] [--priority-labels] [--exclude id,id]
                 [--delay 1.0] [--yes]

Without --yes this is a dry run: it prints what would be created and changes nothing.
Drafts that already have an `issue` are skipped (safe to re-run). Uses the `gh` CLI.
Never edits or closes existing issues except to refresh the sub-issue list in the
parents it created. Labels and duplicate titles are checked up front, in dry runs too;
nothing is created if any check fails. Drafts whose parent is not filed are skipped.
"""
import argparse
import json
import re
import subprocess
import sys
import time

import drafts


class GH:
    def api(self, path, method="GET", payload=None, query=None):
        cmd = ["gh", "api", path, "--method", method]
        if query:
            for k, v in query.items():
                cmd += ["-f", f"{k}={v}"]
        inp = json.dumps(payload) if payload is not None else None
        if payload is not None:
            cmd += ["--input", "-"]
        r = subprocess.run(cmd, input=inp, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"gh api {method} {path} failed: {r.stderr.strip()}")
        return json.loads(r.stdout) if r.stdout.strip() else None

    def labels(self, repo):
        r = subprocess.run(["gh", "api", f"repos/{repo}/labels", "--paginate", "--jq", ".[].name"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"cannot list labels of {repo}: {r.stderr.strip()}")
        return set(r.stdout.split("\n")) - {""}


def ref_of(d):
    return d["meta"].get("issue")


def split_ref(ref):
    m = re.fullmatch(r"([\w.-]+/[\w.-]+)#(\d+)", ref or "")
    if not m:
        raise ValueError(f"bad issue ref {ref!r}")
    return m.group(1), int(m.group(2))


def labels_for(d, args, tier):
    ls = list(d["meta"].get("labels") or [])
    base = args.epic_labels if tier == "epic" else args.labels
    ls += [x for x in (base or "").split(",") if x]
    if args.priority_labels and d["meta"].get("kind") == "bug" and d["meta"].get("severity") in (
            "high", "medium", "low"):
        ls.append("Priority/" + d["meta"]["severity"].capitalize())
    seen, out = set(), []
    for x in ls:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def block(children):
    items = "\n".join(f"- [ ] {c['meta']['issue']} — {c['meta']['title']}" for c in children)
    return f"<!-- sub-issues -->\n{items}\n<!-- /sub-issues -->"


def refresh_parent(gh, parent, all_drafts):
    kids = [c for c in all_drafts if c["meta"].get("parent") == parent["meta"]["id"] and ref_of(c)]
    if not kids or not ref_of(parent):
        return False
    new = block(kids)
    if "<!-- sub-issues -->" in parent["body"]:
        body = re.sub(r"<!-- sub-issues -->.*?<!-- /sub-issues -->", lambda m: new,
                      parent["body"], flags=re.S)
    else:
        body = parent["body"].rstrip() + "\n\n## Sub-issues\n\n" + new + "\n"
    if body == parent["body"]:
        return False
    parent["body"] = body
    drafts.save(parent)
    repo, num = split_ref(ref_of(parent))
    gh.api(f"repos/{repo}/issues/{num}", "PATCH", {"body": body})
    return True


def find_duplicate(gh, repo, title, labels):
    q = f'repo:{repo} is:issue in:title "{title.replace(chr(34), " ")}"'
    for lab in labels:
        if lab.startswith("module/"):
            q += f' label:"{lab}"'
    items = (gh.api("search/issues", query={"q": q}) or {}).get("items", [])
    return next((i for i in items if i["title"] == title), None)


def run(args, gh=None, sleep=time.sleep):
    gh = gh or GH()
    all_drafts = drafts.load(args.report_dir)
    by_id = {d["meta"]["id"]: d for d in all_drafts}
    excl = set(x for x in (args.exclude or "").split(",") if x)
    todo = [d for d in all_drafts if d["meta"]["tier"] == args.tier and d["meta"]["id"] not in excl]
    log, plan = [], []
    repo = args.epic_repo if args.tier == "epic" else args.repo

    # plan, and read-only preflight (labels, duplicates) in dry runs and real runs alike
    label_cache = {}
    for d in todo:
        m = d["meta"]
        parent = by_id.get(m.get("parent")) if m.get("parent") else None
        ls = labels_for(d, args, args.tier)
        if args.tier != "epic" and (not parent or not ref_of(parent)):
            plan.append((d, "SKIP-PARENT", ls, parent))
        elif not ref_of(d):
            plan.append((d, "CREATE", ls, parent))
        elif not m.get("linked") and parent:
            plan.append((d, "LINK", ls, parent))
        else:
            plan.append((d, "SKIP", ls, parent))
    problems = []
    for d, action, ls, parent in plan:
        if action != "CREATE":
            continue
        if repo not in label_cache:
            label_cache[repo] = gh.labels(repo)
        missing = [x for x in ls if x not in label_cache[repo]]
        if missing:
            problems.append(f"{d['meta']['id']}: labels missing in {repo}: {', '.join(missing)}")
        dup = find_duplicate(gh, repo, d["meta"]["title"], ls)
        if dup:
            problems.append(f"{d['meta']['id']}: an issue with this exact title already exists: "
                            f"{dup['html_url']}")
    if problems:
        raise RuntimeError("; ".join(problems) + ". Nothing was created. Ask the user: fix the "
                           "labels (never create labels without approval), retitle the draft, or "
                           "(only if that issue is clearly from an earlier interrupted run of this "
                           "report) set `issue` and `issue_id` in the draft.")

    skipped_parent = 0
    for d, action, ls, parent in plan:
        m = d["meta"]
        if action == "CREATE":
            line = f"CREATE {m['id']} in {repo}: {m['title']}  labels={ls}"
        elif action == "LINK":
            line = f"LINK   {m['id']} ({ref_of(d)}) -> {ref_of(parent)}"
        elif action == "SKIP-PARENT":
            line = f"SKIP   {m['id']}: parent {m.get('parent')} is not filed (excluded or not yet filed)"
            skipped_parent += 1
        else:
            line = f"SKIP   {m['id']} (already filed as {ref_of(d)})"
        print(line)
        log.append(line)
    if skipped_parent:
        print(f"NOTE: {skipped_parent} draft(s) skipped because their parent is not filed.")
    if not args.yes:
        return log

    try:
        for d, action, ls, parent in plan:
            m = d["meta"]
            if action in ("SKIP", "SKIP-PARENT"):
                continue
            if action == "CREATE":
                body = d["body"]
                if parent:
                    prepo, pnum = split_ref(ref_of(parent))
                    body = body.replace("{{parent_url}}", f"https://github.com/{prepo}/issues/{pnum}"
                                        ).replace("{{parent_ref}}", ref_of(parent))
                res = gh.api(f"repos/{repo}/issues", "POST", {"title": m["title"], "body": body,
                                                              "labels": ls})
                m["issue"] = f"{repo}#{res['number']}"
                m["issue_id"] = res["id"]
                d["body"] = body
                drafts.save(d)
                print(f"  created {m['issue']}")
                got = res.get("labels")
                if got is not None:
                    names = {(x["name"] if isinstance(x, dict) else x) for x in got}
                    lost = [x for x in ls if x not in names]
                    if lost:
                        raise RuntimeError(f"{m['issue']} was created but GitHub dropped labels "
                                           f"{lost} (the account may lack triage permission). "
                                           "Stopped; tell the user.")
                sleep(args.delay)
            if parent and not m.get("linked"):
                prepo, pnum = split_ref(ref_of(parent))
                gh.api(f"repos/{prepo}/issues/{pnum}/sub_issues", "POST",
                       {"sub_issue_id": m["issue_id"]})
                m["linked"] = True
                drafts.save(d)
                print(f"  linked to {ref_of(parent)}")
                sleep(args.delay)
    finally:
        parents = {by_id[x["meta"]["parent"]]["meta"]["id"]: by_id[x["meta"]["parent"]]
                   for x in todo if x["meta"].get("parent") in by_id}
        for p in parents.values():
            try:
                refresh_parent(gh, p, all_drafts)
            except RuntimeError as e:
                print(f"WARNING: could not refresh sub-issue list of {p['meta']['id']}: {e}")
    return log


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("report_dir")
    ap.add_argument("--tier", required=True, choices=drafts.TIER_ORDER)
    ap.add_argument("--epic-repo", required=True)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--labels", default="")
    ap.add_argument("--epic-labels", default="")
    ap.add_argument("--priority-labels", action="store_true")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--delay", type=float, default=1.0)
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args(argv)
    try:
        run(args)
    except RuntimeError as e:
        sys.exit(f"STOPPED: {e}")


if __name__ == "__main__":
    main()
