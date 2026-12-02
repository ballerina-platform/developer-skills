import unittest

import check_title
import checklist

TEMPLATE = """## Purpose
> text

## Checklist
- [ ] Linked to an issue
- [ ] Updated the changelog
- [ ] Added tests
- [ ] Updated the spec
- [ ] Checked native-image compatibility
"""


class TitleTest(unittest.TestCase):
    def test_good(self):
        for t in ["fix(listener): reject negative ports", "feat!: drop HTTP/1.0 support",
                  "docs(spec): add retry section", "chore: bump netty to 4.1.100"]:
            self.assertTrue(check_title.check(t)["ok"], t)

    def test_bad(self):
        for t in ["Fix the listener", "fix: Something.", "fix(Listener): x", "wip: x",
                  "feat: " + "x" * 80, "fix:no space"]:
            self.assertFalse(check_title.check(t)["ok"], t)

    def test_warnings(self):
        self.assertTrue(check_title.check("fix: Fixed the bug")["warnings"])
        self.assertFalse(check_title.check("fix: HTTP/2 window handling")["warnings"])


class ChecklistTest(unittest.TestCase):
    def test_apply(self):
        body, rep = checklist.apply(TEMPLATE, [
            {"match": "issue", "state": "done"},
            {"match": "spec", "state": "na", "reason": "no behaviour change"},
            {"match": "native-image", "state": "na", "reason": "no native changes"},
            {"match": "tests", "state": "done"},
        ])
        self.assertIn("- [x] Linked to an issue", body)
        self.assertIn("- [ ] ~~Updated the spec~~ N/A: no behaviour change", body)
        self.assertIn("- [ ] Updated the changelog", body)
        self.assertEqual(rep["open"], ["Updated the changelog"])
        self.assertEqual(len(rep["done"]), 2)

    def test_na_needs_reason(self):
        with self.assertRaises(ValueError):
            checklist.apply(TEMPLATE, [{"match": "spec", "state": "na"}])

    def test_unmatched(self):
        _, rep = checklist.apply(TEMPLATE, [{"match": "nothing", "state": "done"}])
        self.assertEqual(rep["unmatched_decisions"], ["nothing"])

    def test_list(self):
        self.assertEqual(len(checklist.items(TEMPLATE)), 5)


if __name__ == "__main__":
    unittest.main()
