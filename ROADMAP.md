# Roadmap <!-- fables-turn roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

## Items

- [ ] [ROUTINE] Ship `tools/sync-version.py` so a bump can propagate to all four version sites <!-- id:bed9 -->
  - **Problem (measured this review, not predicted)**: `id:0387` synced the three secondary
    sites to `0.4.2` in `a22cb2d` (13:36:08, suite 34 passed), and 25 seconds later the SAME
    integrate ran `version-bump.sh` in `d1a1238` (`chore(release): v0.5.0`, 13:36:33), which
    edits `pyproject.toml` + `uv.lock` and nothing else. At HEAD
    `tests/test_consistency.py::test_version_sync_across_declaration_sites` is RED again
    (`AssertionError: assert '0.5.0' == '0.4.2'`, measured `1 failed, 33 passed`). The bump
    fires AFTER the close inside one integrate, so a hand re-sync item can NEVER close green --
    do not file another one.
  - **The fix this item ships is the PROPAGATOR, not another re-sync.** `release_hook`
    (relay `conventions.md`, routed:bd37) is the mechanism: `version-bump.sh` runs
    `<command> <new-version> <minor|patch>` from the repo root after the manifest edit, and
    every repo-relative path the command PRINTS lands in the same bump commit. Recording that
    key is the owner's (it lives in `~/.config/relay/relay.toml`, outside this repo, and the
    `id:0387` REVIEW_ME box says the command text is his call) -- so ship the command here and
    leave him one line to record.
  - **Acceptance**: `tools/sync-version.py` reads `project.version` from `pyproject.toml` and
    rewrites the other three sites (ARCHITECTURE.md D5: `plugin.yaml`,
    `src/zkm_notmuch/plugin.yaml` -- which must stay byte-identical to the root copy -- and
    `src/zkm_notmuch/convert.py` `PLUGIN_VERSION`) to match. It takes `pyproject.toml` as the
    source of truth, never the reverse. It prints each repo-relative path it CHANGED, one per
    line, nothing else on stdout, exit 0; it is idempotent, so a second run prints nothing and
    still exits 0. It accepts and ignores the two positional args `release_hook` passes. It
    must NOT edit the version in `pyproject.toml` itself (the hook contract forbids it). No
    runtime behaviour of the plugin changes.
  - **Tests**: a new `tests/test_sync_version.py` -- (1) run on a `tmp_path` copy whose
    `pyproject.toml` says a different version: the three sites are rewritten, the three
    repo-relative paths are printed, exit 0; (2) a second run on that copy prints nothing and
    exits 0; (3) `pyproject.toml`'s own version is byte-unchanged by both runs. Patch/copy the
    tree under `tmp_path`; never let the test write the real repo.
    `tests/test_consistency.py::{test_version_sync_across_declaration_sites,test_plugin_yaml_copies_are_identical}`
    must end green (running the new script once in this worktree is the legitimate way to get
    there, and is the current-drift fix).
  - **Done-check**: `PYTHONPATH=src uv run --no-sync pytest -q` fully green, 0 failed.
    Friction to expect: the venv's editable install resolves `zkm_notmuch` to the MAIN
    checkout, so a plain `uv run --no-sync pytest` in a worktree imports the stale module and
    reports a false result; the `PYTHONPATH=src` prefix is required here (measured by the
    id:0387 executor, and again this review).
  - **Out of scope**: editing `~/.config/relay/relay.toml` (owner's, and an executor must not),
    and `version-bump.sh` itself (routed:7b8d carries the fleet-wide question).

## Repo chores (no id; fold into any session)

- `uv.lock` is now committed (flipped 2026-06-12); keep it in sync on dep changes.
