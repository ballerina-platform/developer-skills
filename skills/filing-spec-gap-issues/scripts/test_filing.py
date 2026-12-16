import argparse
import tempfile
import unittest
from pathlib import Path

import drafts
import file_issues
import validate_drafts


def mk(d, name, meta, body="body"):
    p = Path(d, "issues")
    p.mkdir(exist_ok=True)
    (p / name).write_text(drafts.render(meta, body))


def base_meta(id, tier, kind, parent=None, **kw):
    m = {"id": id, "tier": tier, "parent": parent, "kind": kind, "severity": "none",
         "title": f"title {id}", "labels": ["Type/Task"], "rule_ids": [], "known": [],
         "issue": None, "issue_id": None, "linked": False}
    m.update(kw)
    return m


class FakeGH:
    def __init__(self, labels=("Type/Epic", "Type/Task", "Type/Bug", "module/x", "Priority/High")):
        self.calls, self.n, self._labels = [], 100, set(labels)

    def labels(self, repo):
        return self._labels

    def api(self, path, method="GET", payload=None, query=None):
        self.calls.append((method, path, payload))
        if path == "search/issues":
            return {"items": []}
        if method == "POST" and path.endswith("/issues"):
            self.n += 1
            return {"number": self.n, "id": self.n * 10, "html_url": f"u/{self.n}",
                    "labels": [{"name": x} for x in (payload or {}).get("labels", [])]}
        return {}


def ns(report, tier, **kw):
    d = dict(report_dir=report, tier=tier, epic_repo="o/epic", repo="o/lib", labels="module/x",
             epic_labels="Type/Epic", priority_labels=True, exclude="", delay=0, yes=True)
    d.update(kw)
    return argparse.Namespace(**d)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        mk(self.dir, "epic.md", base_meta("epic", "epic", "epic", labels=["Type/Epic"]),
           "E\n<!-- sub-issues -->\n<!-- /sub-issues -->")
        mk(self.dir, "section-1.md", base_meta("section-1", "section", "section", "epic"),
           "Part of {{parent_url}}\n<!-- sub-issues -->\n<!-- /sub-issues -->")
        mk(self.dir, "leaf-1-1.md", base_meta("leaf-1-1", "leaf", "bug", "section-1",
                                                 severity="high", labels=["Type/Bug"]), "bug")

    def tearDown(self):
        self.tmp.cleanup()


class DraftsTest(unittest.TestCase):
    def test_title_with_hash_and_quotes_roundtrip(self):
        for title in ["Fix for issue #123", 'Cookie header with # sign', "123", 'say "hi"', "- dash", "null"]:
            meta, body = drafts.parse(drafts.render({"title": title, "x": None}, "b"))
            self.assertEqual(meta["title"], title)

    def test_ref_with_hash_is_not_a_comment(self):
        meta, _ = drafts.parse("---\nissue: o/r#12  # comment\n---\nb")
        self.assertEqual(meta["issue"], "o/r#12")


class ValidateTest(Base):
    def test_ok(self):
        self.assertEqual(validate_drafts.validate(self.dir), [])

    def test_duplicate_titles_and_fanout(self):
        mk(self.dir, "leaf-9.md", base_meta("leaf-9", "leaf", "bug", "section-1", title="title leaf-1-1"))
        self.assertTrue(any("unique" in p for p in validate_drafts.validate(self.dir)))
        for i in range(101):
            mk(self.dir, f"fan-{i}.md", base_meta(f"fan-{i}", "leaf", "bug", "section-1"))
        self.assertTrue(any("sub-issues" in p for p in validate_drafts.validate(self.dir)))

    def test_missing_parent(self):
        mk(self.dir, "leaf-2.md", base_meta("leaf-2", "leaf", "bug", "nope"))
        self.assertTrue(any("not found" in p for p in validate_drafts.validate(self.dir)))

    def test_security_marker_and_overlap(self):
        mk(self.dir, "leaf-3.md", base_meta("leaf-3", "leaf", "bug", "section-1", rule_ids=["5.4/r2"]),
           "NON-PUBLIC details")
        Path(self.dir, "security.md").write_text("Rule 5.4/r2 leaks data. NON-PUBLIC")
        probs = validate_drafts.validate(self.dir)
        self.assertTrue(any("NON-PUBLIC" in p for p in probs))
        self.assertTrue(any("security.md" in p for p in probs))


class FilingTest(Base):
    def test_dry_run_changes_nothing(self):
        gh = FakeGH()
        file_issues.run(ns(self.dir, "epic", yes=False), gh)
        self.assertEqual([c for c in gh.calls if c[0] != "GET"], [])
        self.assertIsNone(drafts.load(self.dir)[0]["meta"]["issue"])

    def test_full_flow_and_resume(self):
        gh = FakeGH()
        file_issues.run(ns(self.dir, "epic"), gh)
        file_issues.run(ns(self.dir, "section"), gh)
        file_issues.run(ns(self.dir, "leaf"), gh)
        by = {d["meta"]["id"]: d for d in drafts.load(self.dir)}
        self.assertEqual(by["epic"]["meta"]["issue"], "o/epic#101")
        self.assertEqual(by["section-1"]["meta"]["issue"], "o/lib#102")
        self.assertTrue(by["leaf-1-1"]["meta"]["linked"])
        self.assertIn("https://github.com/o/epic/issues/101", by["section-1"]["body"])
        self.assertIn("o/lib#103", by["section-1"]["body"])  # sub-issue list refreshed
        self.assertIn("o/lib#102", by["epic"]["body"])
        posts = [c for c in gh.calls if c[0] == "POST" and c[1].endswith("/issues")]
        self.assertEqual(len(posts), 3)
        self.assertIn("Priority/High", posts[2][2]["labels"])
        n = len(gh.calls)
        file_issues.run(ns(self.dir, "leaf"), gh)  # re-run: nothing new
        self.assertEqual(len(gh.calls), n)

    def test_exclude(self):
        gh = FakeGH()
        file_issues.run(ns(self.dir, "epic"), gh)
        file_issues.run(ns(self.dir, "section"), gh)
        file_issues.run(ns(self.dir, "leaf", exclude="leaf-1-1"), gh)
        by = {d["meta"]["id"]: d for d in drafts.load(self.dir)}
        self.assertIsNone(by["leaf-1-1"]["meta"]["issue"])

    def test_missing_labels_stops(self):
        gh = FakeGH(labels=("Type/Epic",))
        file_issues.run(ns(self.dir, "epic"), gh)
        with self.assertRaises(RuntimeError):
            file_issues.run(ns(self.dir, "section"), gh)

    def test_dry_run_checks_labels(self):
        gh = FakeGH(labels=())
        with self.assertRaises(RuntimeError):
            file_issues.run(ns(self.dir, "epic", yes=False), gh)
        self.assertEqual([c for c in gh.calls if c[0] == "POST"], [])

    def test_unfiled_parent_is_skipped_not_fatal(self):
        gh = FakeGH()
        log = file_issues.run(ns(self.dir, "section", yes=False), gh)
        self.assertTrue(any("SKIP" in x and "not filed" in x for x in log))

    def test_excluded_section_skips_its_leaves(self):
        gh = FakeGH()
        file_issues.run(ns(self.dir, "epic"), gh)
        file_issues.run(ns(self.dir, "section", exclude="section-1"), gh)
        log = file_issues.run(ns(self.dir, "leaf"), gh)
        self.assertTrue(any("not filed" in x for x in log))
        self.assertEqual([c for c in gh.calls if c[1].endswith("/sub_issues")], [])
        by = {d["meta"]["id"]: d for d in drafts.load(self.dir)}
        self.assertIsNone(by["leaf-1-1"]["meta"]["issue"])

    def test_duplicate_search_is_scoped_by_module_label(self):
        gh = FakeGH()
        seen = []
        orig = gh.api

        def api(path, method="GET", payload=None, query=None):
            if path == "search/issues":
                seen.append(query["q"])
            return orig(path, method, payload, query)

        gh.api = api
        file_issues.run(ns(self.dir, "epic"), gh)
        file_issues.run(ns(self.dir, "section"), gh)
        self.assertIn('label:"module/x"', seen[-1])

    def test_duplicate_title_stops_before_any_write(self):
        class Dup(FakeGH):
            def api(self, path, method="GET", payload=None, query=None):
                if path == "search/issues":
                    return {"items": [{"title": "title epic", "html_url": "u/1"}]}
                return super().api(path, method, payload, query)

        gh = Dup()
        with self.assertRaises(RuntimeError):
            file_issues.run(ns(self.dir, "epic"), gh)
        self.assertEqual([c for c in gh.calls if c[0] == "POST"], [])

    def test_partial_failure_still_refreshes_parent_on_rerun(self):
        mk(self.dir, "leaf-1-2.md", base_meta("leaf-1-2", "leaf", "bug", "section-1",
                                                 severity="low", labels=["Type/Bug", "Nope"]))
        gh = FakeGH()
        file_issues.run(ns(self.dir, "epic"), gh)
        file_issues.run(ns(self.dir, "section"), gh)
        with self.assertRaises(RuntimeError):
            file_issues.run(ns(self.dir, "leaf"), gh)  # Nope label missing: nothing created
        gh2 = FakeGH(labels=("Type/Epic", "Type/Task", "Type/Bug", "module/x", "Priority/High",
                             "Priority/Low", "Nope"))
        gh2.n = 200
        file_issues.run(ns(self.dir, "leaf"), gh2)
        sec = [d for d in drafts.load(self.dir) if d["meta"]["id"] == "section-1"][0]
        self.assertIn("o/lib#201", sec["body"])
        self.assertIn("o/lib#202", sec["body"])

    def test_labels_dropped_by_github_stops(self):
        class Drop(FakeGH):
            def api(self, path, method="GET", payload=None, query=None):
                res = super().api(path, method, payload, query)
                if method == "POST" and path.endswith("/issues"):
                    res["labels"] = []
                return res

        with self.assertRaises(RuntimeError):
            file_issues.run(ns(self.dir, "epic"), Drop())


if __name__ == "__main__":
    unittest.main()
