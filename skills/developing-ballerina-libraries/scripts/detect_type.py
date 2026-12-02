#!/usr/bin/env python3
"""Detect a Ballerina library repo's implementation type and layout.

Usage: detect_type.py <repo-root>
Prints JSON. Uses only the standard library.
"""
import json
import os
import re
import sys
from pathlib import Path


def find(root: Path, name: str, max_depth: int = 3):
    for p in root.rglob(name):
        if "build" in p.parts or ".git" in p.parts or "target" in p.parts:
            continue
        if len(p.relative_to(root).parts) <= max_depth:
            return p
    return None


def read(p: Path) -> str:
    try:
        return p.read_text(errors="ignore")
    except OSError:
        return ""


def detect(root: Path) -> dict:
    root = root.resolve()
    settings = read(root / "settings.gradle")
    submodules = sorted(set(
        m.strip(":") for stmt in re.findall(r"^\s*include\b(.*)$", settings, re.M)
        for m in re.findall(r"['\"]([^'\"]+)['\"]", stmt)))
    name = root.name

    def has(*rel):
        return any((root / r).exists() for r in rel)

    def listing(rel):
        try:
            return os.listdir(root / rel) if rel else os.listdir(root)
        except OSError:
            return []

    def first_named(dirs, names):
        for d in dirs:
            present = listing(d)
            for n in names:
                if n in present:
                    return f"{d}/{n}" if d else n
        return None

    ballerina_build = read(root / "ballerina" / "build.gradle")
    is_tool = bool(find(root, "BalTool.toml")) or name.endswith("-tools")
    has_plugin = bool(find(root, "CompilerPlugin.toml")) or has("compiler-plugin")
    has_native = has("native") or "[platform." in read(
        root / "build-config" / "resources" / "Ballerina.toml"
    )
    generated = (
        "isConnector = true" in ballerina_build.replace("=true", "= true")
        or has("docs/spec/openapi.json", "docs/spec/sanitations.md", "docs/spec/Sanitations.md")
    )

    if is_tool:
        impl = "tool"
    elif has_plugin:
        impl = "compiler-plugin"
    elif has_native:
        impl = "native"
    else:
        impl = "pure"

    if generated:
        category = "generated-connector"
    elif is_tool:
        category = "tool"
    elif "module-ballerinax-" in name:
        category = "handwritten-connector"
    else:
        category = "library"  # protocol libraries are libraries with a spec

    return {
        "repo": name,
        "implementation_type": impl,
        "category_hint": category,
        "gradle_submodules": submodules,
        "has_spec": has("docs/spec/spec.md"),
        "has_proposals": has("docs/proposals"),
        "has_examples": has("examples"),
        "has_ballerina_tests_dir": has("ballerina-tests"),
        "has_load_tests": has("load-tests"),
        "has_test_utils": has("test-utils"),
        "changelog": first_named([""], ["changelog.md", "CHANGELOG.md", "Changelog.md"]),
        "pr_template": first_named([".github", "", "docs"],
                                   ["pull_request_template.md", "PULL_REQUEST_TEMPLATE.md",
                                    "PULL_REQUEST_TEMPLATE"]),
        "notes": [
            "category_hint is a guess from repo name and files; protocol vs library cannot be told apart by layout",
        ],
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: detect_type.py <repo-root>")
    print(json.dumps(detect(Path(sys.argv[1])), indent=2))
