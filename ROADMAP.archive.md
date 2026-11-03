# ROADMAP archive
- [x] Declare `kind: amender` in both plugin.yaml manifests [ROUTINE] <!-- id:d0e9 -->
  - **Acceptance**: `plugin.yaml` AND `src/zkm_notmuch/plugin.yaml` carry
    `kind: amender`; the two files stay byte-identical. After this, core's
    `list_amenders()` includes notmuch and `zkm convert eml` auto-runs it
    (user-observable: tags appear without a manual `zkm convert notmuch`).
  - **Tests**: `tests/test_roadmap_specs.py::test_d0e9_root_plugin_yaml_declares_kind_amender`,
    `::test_d0e9_packaged_plugin_yaml_declares_kind_amender` (GREEN)
  - **Done-check**: `uv run pytest -k "d0e9 or consistency"`
  - **Context**: see ARCHITECTURE.md §D6. Core defaults `kind` to `"converter"`
    when absent (`zkm/convert.py` Plugin dataclass) — that default is why the
    plugin is currently never auto-run. Edit BOTH yaml copies (CLAUDE.md gotcha);
    `tests/test_consistency.py` enforces identity.
- [x] Support `created`-scoped amending (core amender scoping, id:63bb) [ROUTINE] <!-- id:c353 -->
  - **Acceptance**: `convert()` gains a keyword param `created: list[Path] | None = None`.
    When `created` is a list, only message_ids whose md file is in `created`
    (matched via each created file's `message_id` frontmatter; non-md / missing /
    frontmatter-less entries skipped) get amendment records — no queue entries
    are emitted for messages outside the batch. `created=None` keeps today's
    full-sweep behaviour. Core's capability probe (`inspect.signature`) then
    passes `created` automatically after eml converts.
  - **Tests**: `tests/test_roadmap_specs.py::test_c353_convert_declares_created_param`,
    `::test_c353_created_scopes_emits_to_batch`,
    `::test_c353_created_none_full_sweep` (GREEN)
  - **Done-check**: `uv run pytest -k c353`
  - **Context**: ARCHITECTURE.md §D6; core probe in `zkm/convert.py`
    (`_supports_created`, `run_convert`). The notmuch dump itself stays global
    (one subprocess, §D2) — scoping filters the *emit* loop. Keep the existing
    `progress` param working.
- [x] Fail with actionable errors when the notmuch CLI is unavailable or fails [ROUTINE] <!-- id:1af4 -->
  - **Acceptance**: a missing `notmuch` binary (FileNotFoundError from
    subprocess) and a non-zero notmuch exit (CalledProcessError) both raise
    `RuntimeError` with a message that names `notmuch` and, for the non-zero
    case, includes the captured stderr. No raw subprocess tracebacks reach the
    user; core's amender loop then prints its one-line WARN instead of a stack.
  - **Tests**: `tests/test_roadmap_specs.py::test_1af4_missing_notmuch_binary_raises_runtime_error`,
    `::test_1af4_notmuch_failure_includes_stderr` (GREEN)
  - **Done-check**: `uv run pytest -k 1af4`
  - **Context**: `src/zkm_notmuch/convert.py::_load_notmuch_tags` (the
    `subprocess.run(..., check=True)` call). Judgment call logged in
    REVIEW_ME.md (exception type choice).
- [x] Treat explicit `tags_exclude: []` as "exclude nothing" [ROUTINE] <!-- id:df4e -->
  - **Acceptance**: a user who sets `tags_exclude: []` (explicit empty YAML
    list) gets ALL notmuch tags, including system tags like `inbox`. The
    built-in default list still applies when the key is absent or an empty
    string. Comma-string parsing unchanged.
  - **Tests**: `tests/test_roadmap_specs.py::test_df4e_explicit_empty_list_disables_exclusions`,
    `::test_df4e_absent_key_keeps_default_exclusions` (GREEN; the second is the
    behaviour-preserving guard)
  - **Done-check**: `uv run pytest -k df4e`
  - **Context**: `src/zkm_notmuch/convert.py::convert` exclusion resolution
    (`frozenset(...) or _DEFAULT_EXCLUDE` is the falsy-empty trap). See
    ARCHITECTURE.md §D4; judgment call logged in REVIEW_ME.md.
- [x] Propagate notmuch tag REMOVALS to frontmatter [ROUTINE] <!-- id:f103 --> (done 2026-06-24, reconcile-integrate of parked orphan d6e2f3d: emit→emit_set; red spec test_f103_removed_notmuch_tag_is_retracted now green, 31/31)
  - **Acceptance**: deleting a tag in notmuch and re-running the amender removes
    it from frontmatter IFF notmuch was its (sole) producer; idempotent; a
    user/eml-authored tag the notmuch producer never emitted is NEVER retracted.
  - **Tests**: `tests/test_roadmap_specs.py::test_f103_removed_notmuch_tag_is_retracted`
    (RED — legacy additive `emit` set-unions, never shrinks),
    `::test_f103_user_authored_tag_is_not_retracted` (GREEN — attribution guard).
  - **Done-check**: `uv run pytest -k f103`
  - **Context** (reclassified `[HARD — meeting]` → `[ROUTINE]` 2026-06-23, decision
    D2 in zkm `docs/meeting-notes/2026-06-23-1807-zkm-amendments-removal-coherence.md`):
    the prior HARD blocker — "needs a new core-level removal semantic in
    `zkm.amendments`" — has **shipped**. Core now exposes `emit_set` (mode `"set"`,
    `zkm/src/zkm/amendments.py:77`): a DECLARATIVE full-set assert that, on apply,
    diffs the producer's stored set against the new set and drops values
    ref-counting to zero — retracting only `emitted_by: notmuch`'s OWN prior tags,
    never user/eml tags (`tags` is already in core `_SET_FIELDS`). The remaining
    work is a one-line-shaped plugin migration: switch the loop in
    `src/zkm_notmuch/convert.py:85` from `emit(...)` to `emit_set(...)` (identical
    signature) so each sweep asserts notmuch's CURRENT complete tag set per message.
    Keep `created`-scoping (`emit_set`'s diff is scoped to keys reported in the run,
    D4b) and the existing `apply_queue` flow. Update the `from zkm.amendments import`
    line to pull in `emit_set`.

- [x] [ROUTINE] Collapse the duplicated `dev` dependency declaration into one <!-- id:0eb9 -->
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

- [x] [ROUTINE] Ship `tools/sync-version.py` so a bump can propagate to all four version sites <!-- id:bed9 -->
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
