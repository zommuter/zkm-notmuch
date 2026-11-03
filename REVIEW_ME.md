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
  **UPDATE 2026-11-03 (reviewer): this already SHIPPED unconfirmed.** The box asked for a
  confirm-or-invert "before an executor picks the item up"; the item carried no
  `@owner-gated` marker, so nothing stopped dispatch, and commit d99034a (2026-10-23)
  landed the group-survives interpretation. Verified this review: the diff is exactly what
  the spec authorized and no superset of it (`[project.optional-dependencies]` dropped,
  `[dependency-groups] dev = [pytest>=9.0.3, ruff>=0.4]`, `uv.lock` regenerated and
  self-consistent, README/CLAUDE.md on plain `uv sync`, all three `0eb9` specs green).
  The question is unchanged, but inverting now costs a revert plus a doc and spec rewrite
  rather than a spec edit, and the published `dev` extra is gone from `zkm-notmuch`
  metadata as of v0.4.1. **Durable lesson, worth a relay-side item if you agree:** a
  judgment call stated only in a REVIEW_ME box and in the item's prose is not a dispatch
  gate; it needs an `@owner-gated` marker on the ROADMAP line to actually hold an executor.

- [ ] **Version bumps do not reach three of this repo's four version sites** (id:0387)
  `chore(release): v0.4.1` (240bfe2, the relay integrator's `version-bump.sh`) edited
  `pyproject.toml` + `uv.lock` and nothing else, leaving `plugin.yaml`,
  `src/zkm_notmuch/plugin.yaml` and `convert.py:23 PLUGIN_VERSION` at `0.4.0`. The repo's
  own green regression guard
  `tests/test_consistency.py::test_version_sync_across_declaration_sites` has been RED
  since then (measured 2026-11-03: `33 passed, 1 failed`), and the plugin reports `0.4.0`
  to core while the wheel metadata says `0.4.1`. ROADMAP `id:0387` fixes the current
  drift; the DURABLE fix is a `release_hook = "<cmd>"` in this repo's
  `[repos.zkm-notmuch]` block of `~/.config/relay/relay.toml`, which `version-bump.sh`
  runs after the manifest edit and whose printed paths land in the same bump commit
  (relay conventions.md, routed:bd37). I did not write that key: it lives outside this
  repo and the command text is your call. Filed to the cross-project inbox 2026-11-03.
  **UPDATE 2026-11-03 (second reviewer pass) -- the ordering is worse than "it recurs on
  every bump": the bump fires AFTER the close inside ONE integrate, so no hand re-sync item
  can ever close green.** Measured: `a22cb2d` (13:36:08) synced the three secondary sites to
  `0.4.2` and the suite read `34 passed`; `d1a1238` (13:36:33, same integrate,
  `chore(release): v0.5.0`) then moved `pyproject.toml` alone, and at HEAD the guard fails
  `assert '0.5.0' == '0.4.2'` (measured `1 failed, 33 passed`). The integrate's own CHANGELOG
  line ("34 passed") was true at merge and false 25 seconds later at its own tip. I therefore
  did NOT file another re-sync item: `id:bed9` ships `tools/sync-version.py` instead, so your
  remaining decision is one line -- `release_hook = "python tools/sync-version.py"` in
  `[repos.zkm-notmuch]` -- rather than inventing the command text.
  **UPDATE 2026-11-03 (third reviewer pass) -- it recurred a THIRD time, exactly as predicted,
  and the propagator now exists so your one line is the only thing left.** `id:bed9`'s
  integrate bumped `pyproject.toml` to `0.6.0` (`76d3d74`) after the close, leaving the three
  secondary sites at `0.5.1`; the guard was RED at that tip (`assert '0.6.0' == '0.5.1'`,
  measured `1 failed, 34 passed`). I re-synced it by RUNNING the shipped propagator
  (`python3 tools/sync-version.py`, commit `c34f9af`, now `35 passed`), which also confirms
  the tool works on the real tree and not only in its `tmp_path` fixture. The loop is NOT
  closed: whatever bump this review's integrate mints will break the guard a fourth time,
  because the hook is the only thing that runs inside the bump commit. Nothing in this repo
  can fix that -- `~/.config/relay/relay.toml` is yours. Verbatim line to paste into
  `[repos.zkm-notmuch]`: `release_hook = "python3 tools/sync-version.py"`.

- [ ] **The inbound `id:9023` TODO line is 1292 chars and trips three conformance rules**
  `TODO.md:4` was adopted verbatim from `routed:41c7` and now reports
  `length-unshrinkable` (1292 chars against a 500 budget; the shrinker REFUSES it, so
  nothing will ever compact it automatically), `shape-new` (807 chars of prose, id:2d17)
  and `grammar-item-title-long` (1189 chars of title against ~200). All three are that one
  line. It is `[INPUT - access] @manual` and correctly parked, so this blocks nothing, but
  it is the repo's only TODO item and it is unreadable. Splitting the operational detail
  into `docs/ledger-notes/9023.md` would clear all three at once; I left it alone because
  rewriting an adopted inbound access item's text is your call, not a reviewer's.

- [ ] **59 persisting relay-doctor findings present (not re-boxed); revisit when convenient** -- updated 2026-11-03; ids: id:ddb9, id:8206, id:9023, id:2d17, id:6ed1, id:2147, id:a760, id:ba95, id:c074, id:e839, id:6d7e, id:de8d, id:abe7, id:47d7, id:d782, id:95b7, id:a78a, id:678e; 39 without an id; see them in full: `~/.claude/skills/relay/scripts/relay-doctor.sh "$(pwd)"` (review.md 4b, owner-ratified 2026-10-08, decision 33) <!-- relay-doctor-persisting -->
