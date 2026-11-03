"""tools/sync-version.py propagates pyproject.toml's version (id:bed9)."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED = [
    "plugin.yaml",
    "src/zkm_notmuch/plugin.yaml",
    "src/zkm_notmuch/convert.py",
]


def _make_tree(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "src" / "zkm_notmuch").mkdir(parents=True)
    (root / "tools").mkdir()
    shutil.copy(REPO_ROOT / "tools" / "sync-version.py", root / "tools")
    for rel in EXPECTED:
        shutil.copy(REPO_ROOT / rel, root / rel)
    (root / "pyproject.toml").write_text(
        '[project]\nname = "x"\nversion = "9.8.7"\n', encoding="utf-8"
    )
    return root


def _run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(root / "tools" / "sync-version.py"), *args],
        capture_output=True,
        text=True,
        cwd=root,
        check=False,
    )


def test_rewrites_three_sites_then_idempotent(tmp_path):
    root = _make_tree(tmp_path)
    pyproject = (root / "pyproject.toml").read_bytes()

    first = _run(root, "9.8.7", "minor")
    assert first.returncode == 0, first.stderr
    assert first.stdout.splitlines() == EXPECTED
    assert "version: 9.8.7" in (root / "plugin.yaml").read_text()
    assert (root / "plugin.yaml").read_bytes() == (
        root / "src/zkm_notmuch/plugin.yaml"
    ).read_bytes()
    assert 'PLUGIN_VERSION = "9.8.7"' in (root / "src/zkm_notmuch/convert.py").read_text()

    second = _run(root)
    assert second.returncode == 0, second.stderr
    assert second.stdout == ""

    assert (root / "pyproject.toml").read_bytes() == pyproject
