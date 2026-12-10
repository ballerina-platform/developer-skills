import json
import tempfile
import unittest
from pathlib import Path

from pathlib import Path

import coverage
import extract_rules
import match_diff

SPEC = """# Specification: Ballerina Foo Library

_Owners_: x
_Updated_: 2026/11/02

## Introduction
The key words MUST and MAY are as in RFC 2119.

## Contents
- [1. Overview](#1-overview)

## 1. Overview
The library MUST be fast.

## 2. Retry

### 2.1. Description
Resends a request.

### 2.2. Configuration
| Field | Type | Default | Meaning |
|---|---|---|---|
| `count` | `int` | `0` | Retries. `0` disables. |
| `interval` | `decimal` | `0` | Wait in seconds. |

### 2.3. Behaviour
1. The client sends the request.
2. If the attempt fails and fewer than `count` retries were made, the client MUST wait
   and resend.
   More text on the rule.
3. Otherwise it returns the last result.

### 2.4. Errors
| Error | Condition |
|---|---|
| `ClientError` | Retries exhausted. |

### 2.5. Example: Wait times
1. This numbered item is in an example and is ignored.

## 3. Security considerations

The listener MUST reject oversized headers. The listener MAY log them.
"""


class ExtractTest(unittest.TestCase):
    def setUp(self):
        self.sections, self.rules = extract_rules.parse(SPEC)
        self.ids = {r["id"]: r for r in self.rules}

    def test_numbered_rules(self):
        self.assertIn("2.3/r1", self.ids)
        self.assertIn("2.3/r3", self.ids)
        self.assertEqual(self.ids["2.3/r2"]["level"], "must")
        self.assertIn("More text on the rule.", self.ids["2.3/r2"]["text"])
        self.assertEqual(self.ids["2.3/r1"]["level"], "plain")

    def test_tables(self):
        self.assertEqual(self.ids["2.2/count"]["kind"], "config")
        self.assertIn("2.2/interval", self.ids)
        self.assertEqual(self.ids["2.4/ClientError"]["kind"], "error")

    def test_example_and_overview_ignored(self):
        self.assertNotIn("2.5/r1", self.ids)
        self.assertFalse([r for r in self.rules if r["section"].startswith("1")])

    def test_sentence_fallback(self):
        self.assertIn("3/s1", self.ids)
        self.assertIn("3/s2", self.ids)
        self.assertEqual(self.ids["3/s2"]["level"], "may")

    def test_format_and_areas(self):
        fc = extract_rules.format_check(SPEC, self.sections, self.rules)
        self.assertTrue(fc["guide_format"] or fc["reasons"] == ["fewer than 3 numbered feature headings"])
        ar = extract_rules.areas(self.sections, self.rules)
        self.assertTrue(ar)

    def test_write_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            spec = Path(d) / "spec.md"
            spec.write_text(SPEC)
            out = Path(d) / "out"
            import io, contextlib
            with contextlib.redirect_stdout(io.StringIO()):
                extract_rules.main(["x", str(spec), str(out)])
            data = json.loads((out / "rules.json").read_text())
            self.assertTrue(data["rules"])
            self.assertTrue(list((out / "areas").glob("*.json")))


class FixtureTest(unittest.TestCase):
    """Regression: real HTTP spec excerpt (bullets after a list, header rows, slashed IDs)."""

    def setUp(self):
        text = Path(__file__).with_name("fixtures").joinpath("http-excerpt.md").read_text()
        self.sections, self.rules = extract_rules.parse(text)
        self.ids = {r["id"]: r for r in self.rules}

    def test_bullets_kept_and_list_entries_dropped(self):
        for n in (1, 2, 3, 4):
            self.assertIn(f"11.4/b{n}", self.ids)
        self.assertFalse([r for r in self.rules if r["section"] == "11.4" and r["kind"] == "rule"])

    def test_no_header_rows(self):
        self.assertNotIn("18/Id", self.ids)
        self.assertNotIn("11.5/Field", self.ids)

    def test_ids_are_clean(self):
        for rid in self.ids:
            self.assertEqual(rid.count("/"), 1, rid)
            self.assertNotRegex(rid, r"[`\s]")
        self.assertIn("18/ballerina_http:1", self.ids)

    def test_numbered_rules(self):
        self.assertEqual(sum(1 for r in self.rules if r["section"] == "11.5" and r["kind"] == "rule"), 4)


class CoverageTest(unittest.TestCase):
    def test_compute(self):
        rules = [
            {"level": "must", "test_status": "confirmed", "area": 1},
            {"level": "plain", "test_status": "partial", "area": 1},
            {"level": "may", "test_status": "confirmed", "area": 1},
            {"level": "should", "test_status": "n/a", "area": 1},
        ]
        t = coverage.compute(rules)["total"]
        self.assertEqual(t["rules"], 3)
        self.assertEqual(t["coverage"], 66.7)
        self.assertEqual(t["must_coverage"], 50.0)

    def test_conforming(self):
        rules = [{"level": "must", "test_status": "confirmed", "verdict": "conforms"},
                 {"level": "must", "test_status": "untested", "verdict": "code-deviates"},
                 {"level": "may", "test_status": "untested", "verdict": "not-checkable"},
                 {"level": "may", "test_status": "untested", "verdict": None}]
        t = coverage.compute(rules)["total"]
        self.assertEqual((t["conforming"], t["checked"]), (1, 2))


class MatchTest(unittest.TestCase):
    RULES = [
        {"id": "12.1/count", "kind": "config", "level": "plain", "identifiers": ["int"], "text": "count", "section": "12.1"},
        {"id": "12.1/r1", "kind": "rule", "level": "plain", "identifiers": ["interval", "int"], "text": "x", "section": "12.1"},
        {"id": "7.1/r3", "kind": "rule", "level": "plain", "identifiers": ["boolean", "int", "string"], "text": "y", "section": "7.1"},
    ]
    DIFF = """diff --git a/ballerina/retry.bal b/ballerina/retry.bal
--- a/ballerina/retry.bal
+++ b/ballerina/retry.bal
@@ -1 +1 @@
-    int interval = 1;
+    int count = 3; boolean x = true; string s = "";
diff --git a/docs/spec/spec.md b/docs/spec/spec.md
--- a/docs/spec/spec.md
+++ b/docs/spec/spec.md
@@ -1 +1 @@
-old interval
+new interval string
"""

    def test_type_names_ignored_and_rare_ranked(self):
        res = match_diff.match(self.RULES, self.DIFF, [{"id": "12.1", "title": "Retry"}])
        got = [c["id"] for c in res["candidates"]]
        self.assertEqual(got[0] in ("12.1/count", "12.1/r1"), True)
        self.assertNotIn("7.1/r3", got)  # only matches on stop-listed type names
        self.assertEqual(res["spec_files"], ["docs/spec/spec.md"])

    def test_spec_hunks_not_matched(self):
        rules = [{"id": "3/r1", "kind": "rule", "level": "plain", "identifiers": ["interval"], "text": "z", "section": "3"}]
        diff = "diff --git a/docs/spec/spec.md b/docs/spec/spec.md\n--- a/docs/spec/spec.md\n+++ b/docs/spec/spec.md\n@@ -1 +1 @@\n-a\n+interval\n"
        self.assertEqual(match_diff.match(rules, diff)["candidates"], [])

    def test_plus_plus_content_line(self):
        diff = "diff --git a/a.bal b/a.bal\n--- a/a.bal\n+++ b/a.bal\n@@ -1 +1,2 @@\n ctx\n+++ interval\n"
        rules = [{"id": "3/r1", "kind": "rule", "level": "plain", "identifiers": ["interval"], "text": "z", "section": "3"}]
        self.assertTrue(match_diff.match(rules, diff)["candidates"])


if __name__ == "__main__":
    unittest.main()
