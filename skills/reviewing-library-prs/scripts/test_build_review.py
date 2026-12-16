import unittest

import build_review

DIFF = """diff --git a/ballerina/a.bal b/ballerina/a.bal
index 111..222 100644
--- a/ballerina/a.bal
+++ b/ballerina/a.bal
@@ -10,3 +10,4 @@ function f() {
 ctx
-old
+new1
+new2
 tail
diff --git a/docs/spec/spec.md b/docs/spec/spec.md
--- a/docs/spec/spec.md
+++ b/docs/spec/spec.md
@@ -1,2 +1,2 @@
-x
+y
 z
"""


def f(**kw):
    d = {"id": "R1", "severity": "medium", "category": "tests", "title": "t", "body": "b",
         "path": None, "line": None, "side": "RIGHT", "suggestion": None}
    d.update(kw)
    return d


class CommentableTest(unittest.TestCase):
    def test_lines(self):
        c = build_review.commentable(DIFF)
        self.assertEqual(set(c["ballerina/a.bal"]["RIGHT"]), {10, 11, 12, 13})
        self.assertEqual(set(c["ballerina/a.bal"]["LEFT"]), {10, 11, 12})
        self.assertEqual(set(c["docs/spec/spec.md"]["RIGHT"]), {1, 2})


EDGE = """diff --git a/sp ace.bal b/sp ace.bal
--- a/sp ace.bal\t
+++ b/sp ace.bal\t
@@ -1 +1,3 @@
 keep
+++ looks like a header
+added
diff --git a/gone.bal b/gone.bal
deleted file mode 100644
--- a/gone.bal
+++ /dev/null
@@ -1,2 +0,0 @@
-one
-two
diff --git a/b.bal b/b.bal
--- a/b.bal
+++ b/b.bal
@@ -1,2 +1,2 @@
 a
-x
+y
@@ -20,2 +20,2 @@
 m
-p
+q
"""


class EdgeTest(unittest.TestCase):
    def test_path_with_space_and_plusplus_line(self):
        c = build_review.commentable(EDGE)
        self.assertEqual(set(c["sp ace.bal"]["RIGHT"]), {1, 2, 3})

    def test_deleted_file_left_lines(self):
        c = build_review.commentable(EDGE)
        self.assertEqual(set(c["gone.bal"]["LEFT"]), {1, 2})

    def test_multiline_must_stay_in_one_hunk(self):
        f = {"id": "R", "severity": "low", "category": "tests", "title": "t", "body": "b",
             "path": "b.bal", "line": 20, "start_line": 2, "side": "RIGHT", "suggestion": None}
        p, r = build_review.build(EDGE, [f], "abc")
        self.assertEqual(len(p["comments"]), 0)
        self.assertEqual(r["summary"], 1)

    def test_security_finding_refused(self):
        f = {"id": "S1", "severity": "high", "category": "functional", "title": "t", "body": "b",
             "path": None, "line": None, "side": "RIGHT", "suggestion": None, "security": True}
        with self.assertRaises(ValueError):
            build_review.build(EDGE, [f], "abc")


class BuildTest(unittest.TestCase):
    def test_inline_and_summary(self):
        p, r = build_review.build(DIFF, [
            f(id="R1", path="ballerina/a.bal", line=12, title="inline one"),
            f(id="R2", title="general one"),
            f(id="R3", path="ballerina/a.bal", line=99, title="outside diff"),
        ], "abc", 2)
        self.assertEqual(len(p["comments"]), 1)
        self.assertEqual(p["comments"][0]["line"], 12)
        self.assertEqual(r["summary"], 2)
        self.assertEqual(r["demoted"][0]["id"], "R3")
        self.assertIn("round 2", p["body"])
        self.assertEqual(p["event"], "COMMENT")

    def test_default_event_request_changes(self):
        _, r = build_review.build(DIFF, [f(category="spec-gap")], "abc")
        self.assertEqual(r["default_event"], "REQUEST_CHANGES")
        _, r = build_review.build(DIFF, [f(category="functional")], "abc")
        self.assertEqual(r["default_event"], "REQUEST_CHANGES")

    def test_override_and_no_approve(self):
        p, _ = build_review.build(DIFF, [f(category="functional")], "abc", event="COMMENT")
        self.assertEqual(p["event"], "COMMENT")
        with self.assertRaises(ValueError):
            build_review.build(DIFF, [f()], "abc", event="APPROVE")

    def test_suggestion_and_multiline(self):
        p, _ = build_review.build(DIFF, [f(path="ballerina/a.bal", line=12, start_line=11,
                                           suggestion="new3")], "abc")
        c = p["comments"][0]
        self.assertIn("```suggestion\nnew3\n```", c["body"])
        self.assertEqual(c["start_line"], 11)

    def test_left_side(self):
        p, _ = build_review.build(DIFF, [f(path="ballerina/a.bal", line=11, side="LEFT")], "abc")
        self.assertEqual(p["comments"][0]["side"], "LEFT")


if __name__ == "__main__":
    unittest.main()
