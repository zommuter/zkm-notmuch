# Roadmap <!-- fables-turn roadmap v1 -->

Executor-facing task spec. Each item is sized for ONE Sonnet session. Items are
the single source of truth — TODO.md carries only a summary line. Executors tick
checkboxes; only the reviewer adds, removes, or re-scopes items.

## Items

- [ ] [ROUTINE] Collapse the duplicated `dev` dependency declaration into one <!-- id:0eb9 -->
  - **Problem**: `pyproject.toml` declares dev deps twice -- `[project.optional-dependencies]
    dev = [pytest>=8, ruff>=0.4]` and `[dependency-groups] dev = [pytest>=9.0.3]`. `uv sync`
    installs only the group, so a fresh dev env has NO venv-pinned `ruff` and the documented
    `uv run ruff check` silently resolves whatever `ruff` is on PATH (measured 2026-10-23:
    ruff absent from `.venv/bin`, `uv run --no-sync ruff --version` answered 0.16.6 from
    outside the venv). The two pytest floors (>=8 vs >=9.0.3) can also disagree.
  - **Acceptance**: dev deps are declared in exactly ONE place, `[dependency-groups] dev`,
    carrying both `pytest` (keep the >=9.0.3 floor) and `ruff>=0.4`;
    `[project.optional-dependencies]` no longer carries a `dev` key; `uv.lock` is refreshed and
    committed in the same commit; `README.md` and `CLAUDE.md` no longer instruct
    `uv sync --extra dev` for the dev env, and `uv sync` alone is enough to get both tools.
    The full suite stays green (31 existing tests plus this item's three).
  - **Tests**: `tests/test_roadmap_specs.py::test_0eb9_dev_deps_declared_once`,
    `::test_0eb9_dev_group_carries_pytest_and_ruff`,
    `::test_0eb9_docs_do_not_instruct_extra_dev` -- all three RED at handoff.
  - **Done-check**: `uv run pytest -k 0eb9` green, then `uv run pytest` fully green.
  - **Judgment call** (see `REVIEW_ME.md`): the spec picks the dependency-GROUP as the
    survivor and DROPS the published `dev` extra. That is a (dev-only) package-metadata
    change -- an external consumer doing `pip install zkm-notmuch[dev]` would lose the extra.
    Confirm or invert before an executor picks this up.

## Repo chores (no id; fold into any session)

- `uv.lock` is now committed (flipped 2026-06-12); keep it in sync on dep changes.
