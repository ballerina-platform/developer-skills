import tempfile
import unittest
from pathlib import Path

from detect_type import detect


def make(root: Path, files):
    for f in files:
        p = root / f
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("")


class DetectTest(unittest.TestCase):
    def test_root_level_template_is_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "graphql-tools"
            make(root, ["pull_request_template.md"])
            self.assertIsNone(detect(root)["pr_template"])

    def test_submodules_and_templates(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "module-ballerinax-rabbitmq"
            make(root, ["pull_request_template.md", ".github/pull_request_template.md", "CHANGELOG.md"])
            (root / "settings.gradle").write_text(
                "include ':checkstyle'\ninclude ':rabbitmq-ballerina', ':rabbitmq-native'\n"
                'include "${packageName}-examples"\n')
            r = detect(root)
            self.assertIn("rabbitmq-native", r["gradle_submodules"])
            self.assertEqual(r["changelog"], "CHANGELOG.md")
            self.assertEqual(r["pr_template"], ".github/pull_request_template.md")

    def run_case(self, name, files):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / name
            make(root, files)
            return detect(root)

    def test_pure(self):
        r = self.run_case("module-ballerina-regex", ["ballerina/regex.bal", "docs/spec/spec.md"])
        self.assertEqual(r["implementation_type"], "pure")
        self.assertTrue(r["has_spec"])

    def test_native(self):
        r = self.run_case("module-ballerina-io", ["native/build.gradle"])
        self.assertEqual(r["implementation_type"], "native")

    def test_compiler_plugin(self):
        r = self.run_case("module-ballerina-http", ["native/x", "compiler-plugin/x", "changelog.md"])
        self.assertEqual(r["implementation_type"], "compiler-plugin")
        self.assertEqual(r["changelog"], "changelog.md")

    def test_tool(self):
        r = self.run_case("graphql-tools", ["config/resources/BalTool.toml"])
        self.assertEqual(r["implementation_type"], "tool")
        self.assertEqual(r["category_hint"], "tool")

    def test_generated_connector(self):
        r = self.run_case("module-ballerinax-github", ["docs/spec/openapi.json"])
        self.assertEqual(r["category_hint"], "generated-connector")

    def test_handwritten_connector(self):
        r = self.run_case("module-ballerinax-kafka", ["native/x"])
        self.assertEqual(r["category_hint"], "handwritten-connector")


if __name__ == "__main__":
    unittest.main()
