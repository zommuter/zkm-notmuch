"""Propagate pyproject.toml's project.version to the other three version sites.

Sites (ARCHITECTURE.md D5): plugin.yaml, src/zkm_notmuch/plugin.yaml and
PLUGIN_VERSION in src/zkm_notmuch/convert.py.  pyproject.toml is the source of
truth and is never written.  Prints each repo-relative path it CHANGED, one per
line; idempotent.  Usable as a relay ``release_hook``: the two positional args
(<new-version> <minor|patch>) are accepted and ignored.
"""

from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SITES = [
    ("plugin.yaml", re.compile(r"^(version:\s*)\S+(\s*)$", re.MULTILINE), r"\g<1>{v}\g<2>"),
    (
        "src/zkm_notmuch/plugin.yaml",
        re.compile(r"^(version:\s*)\S+(\s*)$", re.MULTILINE),
        r"\g<1>{v}\g<2>",
    ),
    (
        "src/zkm_notmuch/convert.py",
        re.compile(r'^(PLUGIN_VERSION\s*=\s*)"[^"]*"', re.MULTILINE),
        r'\g<1>"{v}"',
    ),
]


def main() -> int:
    version = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    for rel, pattern, template in SITES:
        path = ROOT / rel
        text = path.read_text(encoding="utf-8")
        new, n = pattern.subn(template.format(v=version), text, count=1)
        if n != 1:
            print(f"sync-version: no version site found in {rel}", file=sys.stderr)
            return 1
        if new != text:
            path.write_text(new, encoding="utf-8")
            print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
