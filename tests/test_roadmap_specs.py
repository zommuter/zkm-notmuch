"""Spec-as-tests for ROADMAP.md items. Each test carries a # roadmap:XXXX tag.

These tests are intentionally RED at handoff time — an executor is done with an
item when its tests go green (plus a refactor pass), nothing else. Judgment
calls encoded here are listed in REVIEW_ME.md.
"""

from __future__ import annotations

import inspect
import subprocess
import tomllib
from pathlib import Path
from unittest.mock import MagicMock, patch

import frontmatter
import pytest
import yaml

from conftest import make_md, make_store
from zkm_notmuch.convert import convert

REPO_ROOT = Path(__file__).resolve().parent.parent


def _fake_dump(lines: list[str]) -> MagicMock:
    m = MagicMock()
    m.stdout = "\n".join(lines) + "\n"
    return m


# ---------------------------------------------------------------------------
# d0e9 — declare kind: amender in both plugin.yaml manifests
# ---------------------------------------------------------------------------


def test_d0e9_root_plugin_yaml_declares_kind_amender():  # roadmap:d0e9
    data = yaml.safe_load((REPO_ROOT / "plugin.yaml").read_text(encoding="utf-8"))
    assert data.get("kind") == "amender"


def test_d0e9_packaged_plugin_yaml_declares_kind_amender():  # roadmap:d0e9
    manifest = REPO_ROOT / "src" / "zkm_notmuch" / "plugin.yaml"
    data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    assert data.get("kind") == "amender"


# ---------------------------------------------------------------------------
# c353 — created-scoped amending (core amender scoping, id:63bb)
# ---------------------------------------------------------------------------


def test_c353_convert_declares_created_param():  # roadmap:c353
    assert "created" in inspect.signature(convert).parameters


def test_c353_created_scopes_emits_to_batch(tmp_path):  # roadmap:c353
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md1 = make_md(msgs, "msg1.md", message_id="<one@example.com>")
    md2 = make_md(msgs, "msg2.md", message_id="<two@example.com>")

    dump = [
        "+bill -- id:one@example.com",
        "+receipt -- id:two@example.com",
    ]
    with patch("zkm_notmuch.convert.subprocess.run", return_value=_fake_dump(dump)):
        convert(store, {}, created=[md1])

    assert "bill" in frontmatter.load(md1).metadata["tags"]
    # out-of-batch message: untouched AND nothing queued for it
    assert frontmatter.load(md2).metadata["tags"] == []
    queue_root = store / ".zkm-state" / "amendments"
    assert not list(queue_root.rglob("*.json")) if queue_root.exists() else True


def test_c353_created_none_full_sweep(tmp_path):  # roadmap:c353
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md1 = make_md(msgs, "msg1.md", message_id="<one@example.com>")
    md2 = make_md(msgs, "msg2.md", message_id="<two@example.com>")

    dump = [
        "+bill -- id:one@example.com",
        "+receipt -- id:two@example.com",
    ]
    with patch("zkm_notmuch.convert.subprocess.run", return_value=_fake_dump(dump)):
        convert(store, {}, created=None)

    assert "bill" in frontmatter.load(md1).metadata["tags"]
    assert "receipt" in frontmatter.load(md2).metadata["tags"]


# ---------------------------------------------------------------------------
# 1af4 — actionable errors when the notmuch CLI is unavailable or fails
# ---------------------------------------------------------------------------


def test_1af4_missing_notmuch_binary_raises_runtime_error(tmp_path):  # roadmap:1af4
    store = make_store(tmp_path)
    with patch(
        "zkm_notmuch.convert.subprocess.run",
        side_effect=FileNotFoundError("[Errno 2] No such file or directory: 'notmuch'"),
    ):
        with pytest.raises(RuntimeError, match="notmuch"):
            convert(store, {})


def test_1af4_notmuch_failure_includes_stderr(tmp_path):  # roadmap:1af4
    store = make_store(tmp_path)
    err = subprocess.CalledProcessError(
        1, ["notmuch", "dump", "--format=batch-tag"], stderr="database not found"
    )
    with patch("zkm_notmuch.convert.subprocess.run", side_effect=err):
        with pytest.raises(RuntimeError, match="database not found"):
            convert(store, {})


# ---------------------------------------------------------------------------
# df4e — explicit tags_exclude: [] means "exclude nothing"
# ---------------------------------------------------------------------------


def test_df4e_explicit_empty_list_disables_exclusions(tmp_path):  # roadmap:df4e
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md = make_md(msgs, "msg1.md", message_id="<x@y.com>")

    with patch(
        "zkm_notmuch.convert.subprocess.run",
        return_value=_fake_dump(["+inbox +bill -- id:x@y.com"]),
    ):
        convert(store, {"tags_exclude": []})

    tags = frontmatter.load(md).metadata["tags"]
    assert "inbox" in tags
    assert "bill" in tags


def test_df4e_absent_key_keeps_default_exclusions(tmp_path):  # roadmap:df4e
    # Behaviour-preserving boundary guard (green at handoff): no tags_exclude
    # key at all still applies the built-in system-tag list.
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md = make_md(msgs, "msg1.md", message_id="<x@y.com>")

    with patch(
        "zkm_notmuch.convert.subprocess.run",
        return_value=_fake_dump(["+inbox +bill -- id:x@y.com"]),
    ):
        convert(store, {})

    tags = frontmatter.load(md).metadata["tags"]
    assert "inbox" not in tags
    assert "bill" in tags


# ---------------------------------------------------------------------------
# f103 — propagate notmuch tag REMOVALS to frontmatter (emit -> emit_set migration)
# ---------------------------------------------------------------------------


def test_f103_removed_notmuch_tag_is_retracted(tmp_path):  # roadmap:f103
    # First sweep: notmuch asserts {bill, urgent} for the message; both land in
    # frontmatter. Second sweep: notmuch now asserts only {bill} (the user removed
    # `urgent` in notmuch). Because notmuch was `urgent`'s sole producer, the
    # declarative (set) amendment must RETRACT it from frontmatter.
    #
    # RED with the legacy additive `emit` (set-union never shrinks); GREEN once
    # convert.py:85 uses `emit_set` (declarative full-set assert + attribution-aware
    # retraction shipped in zkm.amendments). See ROADMAP id:f103 / zkm meeting
    # 2026-06-23-1807 D2.
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md = make_md(msgs, "msg1.md", message_id="<x@y.com>")

    with patch(
        "zkm_notmuch.convert.subprocess.run",
        return_value=_fake_dump(["+bill +urgent -- id:x@y.com"]),
    ):
        convert(store, {"tags_exclude": []})
    assert "urgent" in frontmatter.load(md).metadata["tags"]

    with patch(
        "zkm_notmuch.convert.subprocess.run",
        return_value=_fake_dump(["+bill -- id:x@y.com"]),
    ):
        convert(store, {"tags_exclude": []})

    tags = frontmatter.load(md).metadata["tags"]
    assert "urgent" not in tags, "notmuch-removed tag must be retracted from frontmatter"
    assert "bill" in tags, "still-present notmuch tag must remain"


def test_f103_user_authored_tag_is_not_retracted(tmp_path):  # roadmap:f103
    # Attribution guard: a tag the USER (or eml) authored — never emitted by the
    # notmuch producer — must survive even when notmuch asserts a set that omits it.
    # emit_set retracts only the producer's OWN prior claims (emitted_by-scoped).
    store = make_store(tmp_path)
    msgs = store / "mail" / "messages"
    md = make_md(msgs, "msg1.md", message_id="<x@y.com>", tags=["keepme"])

    with patch(
        "zkm_notmuch.convert.subprocess.run",
        return_value=_fake_dump(["+bill -- id:x@y.com"]),
    ):
        convert(store, {"tags_exclude": []})

    tags = frontmatter.load(md).metadata["tags"]
    assert "keepme" in tags, "user-authored tag must never be retracted by notmuch"
    assert "bill" in tags


# ---------------------------------------------------------------------------
# 0eb9 — one dev-dependency declaration, not two
# ---------------------------------------------------------------------------
#
# RED at handoff (2026-10-23): pyproject declares dev deps twice, and the two
# declarations disagree on the pytest floor. `uv sync` installs ONLY the
# dependency-group, so a fresh dev env has no venv-pinned ruff and the
# documented `uv run ruff check` falls through to whatever ruff is on PATH.
# The spec picks `[dependency-groups] dev` as the single survivor — a judgment
# call recorded in REVIEW_ME.md, because dropping the published `dev` extra is
# a (dev-only) package-metadata change.


def _pyproject() -> dict:
    return tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def _group_names(specs: list[str]) -> set[str]:
    """Bare distribution names from PEP 508-ish requirement strings."""
    out = set()
    for spec in specs:
        name = spec.split(";")[0].strip()
        for sep in (">=", "<=", "==", "!=", "~=", ">", "<", "["):
            name = name.split(sep)[0]
        out.add(name.strip().lower())
    return out


def test_0eb9_dev_deps_declared_once():  # roadmap:0eb9
    data = _pyproject()
    extras = data.get("project", {}).get("optional-dependencies", {})
    groups = data.get("dependency-groups", {})
    assert "dev" in groups, "the dependency-group is the intended survivor"
    assert "dev" not in extras, (
        "dev deps must be declared in exactly ONE place; a `dev` extra AND a `dev` "
        "dependency-group drift apart (pytest>=8 vs pytest>=9.0.3 at handoff)"
    )


def test_0eb9_dev_group_carries_pytest_and_ruff():  # roadmap:0eb9
    groups = _pyproject().get("dependency-groups", {})
    names = _group_names(groups.get("dev", []))
    # Both tools are documented in CLAUDE.md's Commands block, so a plain
    # `uv sync` must install both.
    assert "pytest" in names, f"dev group must pin pytest; got {sorted(names)}"
    assert "ruff" in names, (
        f"dev group must pin ruff so `uv run ruff check` uses the venv copy; got "
        f"{sorted(names)}"
    )


def test_0eb9_docs_do_not_instruct_extra_dev():  # roadmap:0eb9
    # Doc-drift guard: once the extra is gone, `uv sync --extra dev` is a command
    # that fails, so no doc may still prescribe it.
    offenders = []
    for rel in ("README.md", "CLAUDE.md"):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), start=1):
            if "--extra dev" in line:
                offenders.append(f"{rel}:{lineno}: {line.strip()}")
    assert not offenders, "docs still instruct `--extra dev`:\n" + "\n".join(offenders)
