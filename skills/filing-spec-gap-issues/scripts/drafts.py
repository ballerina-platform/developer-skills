"""Read and write issue draft files (front matter + Markdown body). Standard library only."""
import json
import re
from pathlib import Path

TIER_ORDER = ["epic", "section", "leaf"]
KEY = re.compile(r"^([A-Za-z_][\w-]*):\s*(.*)$")
_DECODER = json.JSONDecoder()


def _value(raw):
    raw = raw.strip()
    if raw.startswith('"'):
        val, _ = _DECODER.raw_decode(raw)
        return val
    raw = re.sub(r"\s+#.*$", "", raw).strip()
    if raw in ("", "null", "~"):
        return None
    if raw in ("true", "false"):
        return raw == "true"
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [x.strip().strip("'\"") for x in inner.split(",")] if inner else []
    if re.fullmatch(r"-?\d+", raw):
        return int(raw)
    return raw.strip("'\"")


def _dump(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(str(x) for x in v) + "]"
    s = str(v)
    if (s == "" or re.search(r"\s#", s) or s != s.strip() or s[0] in "[\"'-" or s[-1] in "\"'"
            or s in ("null", "true", "false", "~") or re.fullmatch(r"-?\d+", s)):
        return json.dumps(s)
    return s


def parse(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing front matter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end is None:
        raise ValueError("unterminated front matter")
    meta = {}
    for ln in lines[1:end]:
        if not ln.strip():
            continue
        m = KEY.match(ln)
        if not m:
            raise ValueError(f"bad front matter line: {ln!r}")
        meta[m.group(1)] = _value(m.group(2))
    return meta, "\n".join(lines[end + 1:]).lstrip("\n")


def render(meta, body):
    head = "\n".join(f"{k}: {_dump(v)}" for k, v in meta.items())
    return f"---\n{head}\n---\n{body}"


def load(report_dir):
    out = []
    for p in sorted(Path(report_dir, "issues").glob("*.md")):
        meta, body = parse(p.read_text())
        out.append({"path": p, "meta": meta, "body": body})
    return out


def save(draft):
    draft["path"].write_text(render(draft["meta"], draft["body"]))
