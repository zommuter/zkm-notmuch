# Human review queue <!-- budget: 15 min -->

Judgment calls encoded in red tests — confirm or correct the interpretation.
Max ~10 open boxes; the reviewer prunes resolved ones each review turn.

- [ ] **Which `dev` declaration survives?** (id:0eb9)
  `pyproject.toml` declares dev deps twice: a `[project.optional-dependencies] dev`
  extra (`pytest>=8`, `ruff>=0.4`) and a `[dependency-groups] dev` group
  (`pytest>=9.0.3`). `uv sync` installs only the group, so a fresh dev env has no
  venv-pinned `ruff` (measured 2026-10-23: `ruff` is absent from `.venv/bin`, and
  `uv run --no-sync ruff --version` answered 0.16.6 from outside the venv) -- the
  `uv run ruff check` line in CLAUDE.md silently lints with an unpinned tool.
  **The RED spec picks the dependency-GROUP and drops the extra**, because `uv sync`
  with no flags is what every doc and every relay child actually runs. The cost: the
  published wheel loses its `dev` extra, so `pip install zkm-notmuch[dev]` would stop
  resolving. That is dev-only metadata and no known consumer uses it, but it IS a
  public-metadata change, so confirm or invert before an executor picks the item up.
  Inverting means: delete the group, keep the extra, and change the docs to
  `uv sync --extra dev` throughout (which also needs
  `tests/test_roadmap_specs.py::test_0eb9_docs_do_not_instruct_extra_dev` rewritten
  the other way round).

- [ ] **44 persisting relay-doctor findings present (not re-boxed); revisit when convenient** -- updated 2026-11-03; ids: id:ddb9, id:ba95, id:c56a, id:cb9e, id:4ac9, id:c074, id:e839, id:6d7e, id:de8d, id:abe7, id:47d7, id:d782, id:2d17, id:678e; 32 without an id; see them in full: `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"` (review.md 4b, owner-ratified 2026-10-08, decision 33) <!-- relay-doctor-persisting -->
