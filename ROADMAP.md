# Roadmap <!-- fables-turn roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

## Items

- [x] [ROUTINE] Re-sync the version across all four declaration sites after the v0.4.1 bump <!-- id:0387 -->
  - **Problem**: `chore(release): v0.4.1` (240bfe2, the relay integrator's `version-bump.sh`)
    edited `pyproject.toml` + `uv.lock` only. The repo declares its version at FOUR sites
    (ARCHITECTURE.md D5 / `tests/test_consistency.py` docstring): `pyproject.toml` (now
    `0.4.1`), `plugin.yaml` (`0.4.0`), `src/zkm_notmuch/plugin.yaml` (`0.4.0`, must stay
    byte-identical to the root copy) and `src/zkm_notmuch/convert.py:23`
    `PLUGIN_VERSION` (`0.4.0`). The repo's own GREEN regression guard
    `tests/test_consistency.py::test_version_sync_across_declaration_sites` has been RED
    since 2026-10-23 as a result (measured 2026-11-03: `33 passed, 1 failed`), and the
    plugin therefore reports `0.4.0` to core while the wheel metadata says `0.4.1`.
  - **Acceptance**: all four sites read the same version (`0.4.1`, or whatever
    `pyproject.toml` carries when you pick this up -- take `pyproject.toml` as the source of
    truth and move the other three to match, never the reverse); the two `plugin.yaml`
    copies stay byte-identical; no other behaviour changes.
  - **Tests**: `tests/test_consistency.py::test_version_sync_across_declaration_sites`
    (already present, currently RED -- a regressed green guard, not a new spec) and
    `::test_plugin_yaml_copies_are_identical` (must stay green).
  - **Done-check**: `uv run --no-sync pytest -q` fully green (34 passed, 0 failed).
  - **Note**: this will recur on every future bump until the relay side propagates it.
    The durable fix is a `release_hook` in this repo's `[repos.zkm-notmuch]` relay.toml
    block; filed to the cross-project inbox 2026-11-03 and surfaced in `REVIEW_ME.md`.
    Do NOT edit `~/.config/relay/relay.toml` from an executor turn.

## Repo chores (no id; fold into any session)

- `uv.lock` is now committed (flipped 2026-06-12); keep it in sync on dep changes.
