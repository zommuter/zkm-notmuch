# Relay log <!-- merge=union; append-only — never edit or reorder past entries -->

## 2026-06-15 16:13 — review (claude-opus-4-8, fable-standin, relay-loop)

review 20260615-1613: audited the 1 commit since relay-ckpt-20260615-1127 (the id:f103
sizing-handback). Window touched ONLY RELAY_LOG.md — no code, no test files changed,
deleted, or weakened (test-integrity audit clean by construction: 0 test diffs). Verified
the handback's claims independently: baseline suite 29/29 green in the main checkout;
worktree HEAD == main checkout HEAD (64665f1); the core blocker is real —
`zkm/amendments.py::merge_fields` (~L134) merges `tags` set-UNION only with no retraction
semantic. id:f103 correctly stays OPEN as [HARD]; no checkbox was gamed. Re-derivation:
nothing closed (nothing went green), nothing promoted/demoted. Added a Design-gate note to
the f103 ROADMAP item recording the /meeting-on-core-removal-semantic prerequisite + the
(a)core-retract-mode / (b)plugin-diff split, so a future strong session doesn't re-derive
it cold (re-scope, no new id). Spec-drift §4: refreshed the CLAUDE.md Relay-contract
pointer marker v3 → v4 (body already current). README/ARCHITECTURE unchanged this window —
no user-facing drift. BDD: features/convert-notmuch.feature is all @manual (no behave
runner) and unchanged — pre-existing human checklist, nothing new to surface. REVIEW_ME 0
open. routine_open=0 (the only open ROADMAP item is [HARD], design-gated).

## 2026-06-15 11:52 — hard-execute (claude-opus-4-8, fable-standin, relay-loop)

hard 20260615-1152: SIZED the only open [HARD] item id:f103 (propagate notmuch tag
REMOVALS to frontmatter) and DEFERRED it — too large for one bounded turn, no code
written, f103 stays open. HANDBACK below.

HANDBACK (id:f103, sizing): The item cannot finish cleanly+green in a single
single-repo turn for four interlocking reasons. (1) Cross-repo: the core dependency
is in a DIFFERENT repo (`~/src/zkm/src/zkm/amendments.py`), outside this child's
single-repo worktree; conventions.md mandates one subagent per repo. (2) Missing core
primitive: `zkm/amendments.py::merge_fields` implements tags as set-UNION ONLY
(`sorted(set(existing) | set(value))`, ~line 132) — `emit()` records additive fields,
there is NO retraction semantic. Removal requires a NEW core-level field-merge mode
(retract), a design decision with its own acceptance/tests/idempotence. (3)
Attribution-aware reconciliation: retract a tag ONLY if the `<md>.amendments.json`
sidecar attributes it to `emitted_by: notmuch`, never user-/eml-authored tags —
needs prior-attribution diffing. (4) Data-loss risk: wrongly retracting a
user-authored tag is destructive; a half-correct removal path is worse than leaving
it open (ROADMAP "Why HARD" note flags exactly this). The ROADMAP acceptance is an
explicit SKETCH, not a closed spec — it needs a design pass (likely a /meeting on the
core removal semantic) before it is even single-turn-HARD-ready. Recommended split for
a future strong session: (a) add a retract field-merge mode to `zkm.amendments` in the
CORE repo with its own red-green; (b) plugin-side diff (prior notmuch-attributed tags
minus current notmuch tags) emitting retraction records. No checkbox ticked, no test
manufactured. Baseline suite 29/29 green in the main checkout (the worktree's `../../`
editable-zkm source can't resolve under ~/.cache/ — known friction, not a defect; HEAD
is identical to the main checkout). routine_open=0; REVIEW_ME unchanged (0 open).

## 2026-06-13 — executor (claude-sonnet-4-6)

Worked id:d0e9, id:c353, id:1af4, id:df4e — all four ROUTINE items in one session.
d0e9: added `kind: amender` to both plugin.yaml files (root + src/zkm_notmuch/).
c353: added `created: list[Path] | None = None` kwarg to `convert()`; scoping filters
the emit loop while keeping the full notmuch dump global (one subprocess per spec).
Used `frontmatter.load` to read message_id from each created-batch md file.
1af4: wrapped `FileNotFoundError` and `CalledProcessError` in `RuntimeError` with
actionable messages that name `notmuch` and include stderr for non-zero exits.
df4e: replaced the falsy `frozenset(...) or _DEFAULT_EXCLUDE` trap with a sentinel
sentinel-based key-absent check; explicit empty list now means "exclude nothing".
Friction: worktree's `../../` relative zkm path doesn't resolve (worktree is two extra
levels deep under ~/.cache/); used absolute-path pyproject.toml temporarily for the
test run, reverted before commit. 29/29 tests green.

## 2026-06-12 22:03 — reviewer (claude-fable-5)

Handoff: first CLAUDE.md + ARCHITECTURE.md (D1-D6); README de-staled to zkm-config.yaml keys. Suite was collection-broken since SB5 — repaired to 16 green + consistency guards. KEY FIND: plugin.yaml lacks kind:amender so core never auto-runs the first amender after eml converts — top ROUTINE d0e9. ROADMAP 4 ROUTINE (d0e9, c353 created-scoped amending per core id:63bb, 1af4 CLI errors, df4e empty tags_exclude) + 1 HARD (f103 tag-removal propagation needs attribution-aware core semantics). 8 red specs; uv.lock now committed; @manual Gherkin; 3 REVIEW_ME.

## 2026-06-13 10:11 — executor (sonnet, relay-loop)

executor: all four ROUTINE items complete (d0e9 kind:amender, c353 created-scoped amending, 1af4 actionable CLI errors, df4e empty tags_exclude); 29/29 tests green

## 2026-06-13 15:11 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: cf5e887 audited clean (docs-only, no gaming surface, 29 tests green); contract pointer v1→v2, ROADMAP/TODO synced, plugin-error-contract routed to inbox (4d69)

## 2026-06-13 23:53 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260613-2304: 1 commit audited clean (REVIEW_ME triage only, no code/tests touched), 29 tests green, 4/4 ROUTINE verified, 1 HARD (f103) open, contract pointer v2 in sync

## 2026-06-15 11:04 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

Review window fable-ckpt-20260613-2353..HEAD: one user manual commit (87c71be)
ticking the df4e REVIEW_ME box (interpretation confirmed: explicit `tags_exclude: []`
== exclude-nothing). Trust-but-verify clean: no test files deleted/weakened/skipped,
no implementation changed in the window, so no resurrection/fixture-special-casing
exposure. Full suite 29/29 green (run in the main checkout — the worktree's `../../`
editable-zkm path can't resolve two levels deep under ~/.cache/, known friction, not a
defect; HEAD identical to main checkout so the tree under review is exact). df4e pair
(incl. the absent-key behaviour guard) both pass. BDD `convert-notmuch.feature` is
fully @manual (live notmuch DB) — surfaced as the human checklist, not automated.
Spec-drift §4: migrated the stale relay pointer in CLAUDE.md from
`<!-- fables-executor contract v2 -->` (`/fables-executor` body) to v3
(`/relay executor`). No new ledger items in window (5b no-op). Roadmap unchanged:
d0e9/c353/1af4/df4e closed & verified, f103 [HARD] the only open item.
routine_open=0. REVIEW_ME now 0 open boxes.

## 2026-06-15 11:27 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review 20260615-1104: df4e user-confirm verified clean (29/29 green), stale relay pointer migrated v2→v3; f103 [HARD] the only open item

## 2026-06-15 16:24 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: id:f103 sizing-handback verified clean — no gaming, f103 stays open [HARD] design-gated; baseline 29/29 green; CLAUDE.md pointer v3→v4

## 2026-06-16 20:02 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

handoff no-op: C1-C4 already current, only open item id:f103 [HARD] is design-gated (cross-repo core removal semantic); clean worktree, no commit

## 2026-06-22 21:26 — maintenance (manual, uv.lock cascade)

uv.lock cascade refresh to zkm 0.16.0 — mechanical version-pin only (id:bae5), audit-exempt class (no code/spec change).

## 2026-06-23 17:24 — reviewer (claude-opus-4-8, relay-loop)

review 20260623-172446: audited the single ROADMAP-only commit 372935a (manual
reclassify f103 [HARD — meeting]→[ROUTINE], per zkm meeting D2
2026-06-23-1807-zkm-amendments-removal-coherence). Verified the reclassification is
legitimate: the prior HARD blocker (a core removal semantic) HAS shipped — core
`zkm.amendments.emit_set` (mode "set") with attribution-aware retraction and `tags`
in `_SET_FIELDS` (amendments.py:77). gaming-scan clean (no code/test deletions);
roadmap-lint clean (f103 carries valid [ROUTINE] + id). Baseline 29/29 green (run
against the main checkout — the worktree's editable `zkm = {path=../..}` can't
resolve two levels deep under ~/.cache/, known friction, HEAD identical to main so
the tree is exact). Re-derived f103 cleanly: removed the now-contradictory
**Why HARD**/**Design-gate** "do NOT dispatch" prose that conflicted with the
[ROUTINE] tag, and wrote a red spec
(`test_f103_removed_notmuch_tag_is_retracted` — RED today, GREEN once convert.py:85
switches emit→emit_set) plus a green attribution guard
(`test_f103_user_authored_tag_is_not_retracted` — user/eml tags never retracted),
both verified against the main-checkout venv (1 failed RED + 1 passed). Mini-handoff
done for the reverse-handoff window (5b): the manually-added [ROUTINE] line was
under-specified — back-filled acceptance/done-check/red-spec, reusing id:f103. Ticked
the stale "f103 [HARD]" TODO.md summary twin (id:7bdd) to [ROUTINE]. CLAUDE.md relay
pointer already v4 (no drift). routine_open=1 (f103 now executor-ready).

## 2026-06-23 19:43 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review(f103): verified [HARD→ROUTINE] reclass legit (core emit_set shipped); cleaned contradictory gate prose, wrote red spec + green attribution guard, ticked TODO twin; 29/29 baseline green

## 2026-06-24 13:29 — reviewer (claude-opus-4-8, reconcile)

reconcile-integrate f103 impl (emit→emit_set) from parked orphan d6e2f3d; red spec now green 31/31; v0.4.0

## 2026-06-26 09:41 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: verified ledger-only conformance commit clean (gaming-scan/lints clean, 31/31 green); ROADMAP drained 5/5, synced stale TODO summary id:7bdd, surfaced inbox routed:8b00 dead-letter

## 2026-07-01 14:51 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: doc-only window verified; 31/31 green, ROADMAP 5/5 drained; refreshed contract pointer v4→v6, pruned resolved REVIEW_ME box [id:d0e9,c353,1af4,df4e,f103]

## 2026-07-01 23:25 — reviewer (claude-fable-5, relay-loop)

Fable recheck (genuine Fable, not standin): empty window, gaming-scan clean since 0624, 31/31 green, all 5 closures (d0e9/c353/1af4/df4e/f103) independently confirmed; fixed stale ARCHITECTURE/README/CLAUDE still documenting shipped items as open gaps [id:d0e9,c353,1af4,df4e,f103]

## 2026-07-11 13:31 — reviewer (claude-opus-4-8, fable-standin, relay-loop)

review: verified zkm-notmuch clean — sole diff-window commit was a pure ledger-archival chore; 31/31 tests green, 0 open items, no gaming flags

## 2026-10-23 15:40 -- handoff (claude-opus-5, fable-standin, relay-loop)

handoff C1-C4: contract pointer v6->v26 + stale status line dropped, surface id:9023 laned [INPUT - access] @manual (public-remote push is owner-only), new [ROUTINE] id:0eb9 (duplicated dev dep declaration) with 3 verified-RED specs, 2 @manual BDD scenarios for the f103 retraction journey, 1 REVIEW_ME box; 31 green / 3 expected-red [id:9023,0eb9]

## 2026-10-23 -- executor (sonnet)

Worked id:0eb9 -- dev deps now declared once in [dependency-groups] dev (pytest>=9.0.3, ruff>=0.4); dev extra dropped; README/CLAUDE.md updated; uv.lock hand-edited because `uv lock` cannot resolve editable ../.. from a relay worktree (re-run `uv lock` in the main checkout to confirm no diff).
Friction: tests/test_consistency.py::test_version_sync_across_declaration_sites fails PRE-EXISTING (pyproject 0.4.1 vs plugin.yaml/convert.py 0.4.0), unrelated to this item; 3 specs for 0eb9 green, 33 pass total.
refactor: none needed -- config-only change.

## 2026-10-26 12:05 -- reconcile (auto/human, non-strong by design -- id:c500)

reconcile integrate: chore: id:0eb9: declare dev deps once in [dependency-groups] dev (pytest, ruff); drop dev extra

## 2026-11-03 11:41 -- executor (sonnet, relay-loop)

id:0eb9 already landed on main (37c55f4); the three 0eb9 tests pass; no new commit. Driver should tick the box. [id:0eb9]

## 2026-11-03 12:30 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review window relay-ckpt-20260711-1331..HEAD (28 commits, 11 files, +174/-26). id:0eb9 VERIFIED GREEN: the d99034a diff is exactly what the archived spec authorized and no superset of it, uv.lock was genuinely regenerated by the later zkm-0.25.1 cascade rather than left hand-edited, and `uv run --no-sync pytest -k 0eb9` is 3 passed. gaming-scan clean, provenance-marker candidates clean, roadmap-lint clean, orphan-scan --shipped clean, no `[host:]` tag on the pre-close line, no test file modified in the window (tests/test_roadmap_specs.py was +64/-0). TIERS: pytest ran -- 33 passed, 1 FAILED; the BDD tier (features/convert-notmuch.feature) is wholly `@manual` with no runner, recorded as a manual checklist for the human and never folded into a green claim. NEW FINDING, which the executor reported as friction and nobody filed: `chore(release): v0.4.1` (240bfe2, the integrator's version-bump.sh) touched pyproject.toml + uv.lock only, so plugin.yaml x2 and convert.py PLUGIN_VERSION still read 0.4.0 and the repo's own green regression guard tests/test_consistency.py::test_version_sync_across_declaration_sites has been RED since 2026-10-23. Promoted as new [ROUTINE] id:0387 (fresh id -- TODO.md tracked no such item) with the existing regressed guard as its done-check; the durable relay-side fix (a relay.toml `release_hook`) went to REVIEW_ME + inbox routed:7b8d, not an executor edit. Also: contract pointer refreshed v26 -> v28; the id:0eb9 REVIEW_ME box updated to record that its judgment call SHIPPED unconfirmed because the item carried no owner-gate marker; one box for the 1292-char id:9023 inbound TODO line (length-unshrinkable + shape-new + grammar-item-title-long, all one line). relay-doctor: 7 new, all either that one TODO line (3 of them), the drained-ROADMAP signal, or fleet-wide state (relay-core shadow mismatches); 44 persisting left in the mechanical box. 5b: id:9023 is `[INPUT - access]` and gated, so skipped per 5b, not promoted. [id:0eb9,0387]

## 2026-11-03 12:33 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: id:0eb9 verified green (diff exactly as specced, no superset); found v0.4.1 bump reached only pyproject.toml, leaving plugin.yaml x2 + PLUGIN_VERSION at 0.4.0 and test_version_sync_across_declaration_sites RED since 2026-10-23 -- promoted [ROUTINE] id:0387; contract pointer v26->v28; 33 passed / 1 failed, BDD tier wholly @manual; 2 new REVIEW_ME boxes + inbox routed:7b8d [id:0eb9,0387]

## 2026-11-03 -- executor (sonnet)

Worked id:0387 -- moved plugin.yaml, src/zkm_notmuch/plugin.yaml and convert.py PLUGIN_VERSION from 0.4.0 to 0.4.2 (pyproject.toml's current value; it had advanced past the 0.4.1 named in the item).
Friction: the venv's editable install resolves zkm_notmuch to the main checkout, so pytest in a worktree imports the stale convert.py and stays RED; verified with PYTHONPATH=src (34 passed).
refactor: none needed -- three one-line version literals.

## 2026-11-03 13:36 -- executor (sonnet, relay-loop)

id:0387: plugin.yaml x2 and PLUGIN_VERSION synced to 0.4.2 (pyproject value); 34 passed [id:0387]

## 2026-11-03 13:57 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review window relay-ckpt-20261103-1233..HEAD (8 commits, 10 files, +43/-29). id:0387 VERIFIED GREEN and legitimately closed: a22cb2d moves exactly three version literals (plugin.yaml x2, convert.py PLUGIN_VERSION) to 0.4.2, which was pyproject.toml's value at that commit -- no test touched, gaming-scan clean, the archived item text is verbatim with no acceptance rewrite, and the diff is no superset of ARCHITECTURE.md D5's four-site invariant. BUT the guard is RED again at HEAD: d1a1238 (chore(release): v0.5.0, 25 s after the close, same integrate) moved pyproject.toml alone, so test_version_sync_across_declaration_sites now fails assert '0.5.0' == '0.4.2' (measured 1 failed, 33 passed with PYTHONPATH=src). Because the bump fires AFTER the close within one integrate, a hand re-sync item can never close green -- so instead of filing another one I promoted [ROUTINE] id:bed9 to ship tools/sync-version.py (release_hook contract, routed:bd37: prints each changed repo-relative path, idempotent, pyproject is source of truth), which also fixes the current drift and leaves the owner one relay.toml line to record. Tiers: pytest 33 passed / 1 failed (PYTHONPATH=src; plain uv run imports the main checkout's stale module), ruff check clean, BDD features/convert-notmuch.feature SKIPPED-TIER -- all 7 scenarios are @manual with no runner, unchanged manual checklist for the human. relay-doctor: 2 new (the id:9023 un-promoted line, which is [INPUT - access] and correctly parked; the DRAINED-ROADMAP/handoff line, now answered by id:bed9), 57 persisting in the mechanical box, verdict-invariant replay OK. context-budget.sh --self refused (27 transcripts matched this session, id:6d7e ambiguity) so the budget verdict is unknown this unit, not green. [id:0387,bed9]

## 2026-11-03 13:58 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: id:0387 verified green (3 version literals only, no test touched, no superset of ARCHITECTURE D5) but the guard is RED again at HEAD -- d1a1238 bumped pyproject.toml alone 25 s AFTER the close in the SAME integrate, so no hand re-sync can close green; promoted [ROUTINE] id:bed9 (tools/sync-version.py, release_hook contract) instead of a second re-sync; 33 passed/1 failed with PYTHONPATH=src, ruff clean, BDD tier SKIPPED (7 @manual scenarios, no runner) [id:0387,bed9]

## 2026-11-03 -- executor (claude-sonnet-5-5)

Worked id:bed9 -- shipped tools/sync-version.py (reads pyproject.toml project.version, rewrites plugin.yaml, src/zkm_notmuch/plugin.yaml and PLUGIN_VERSION in convert.py, prints each changed repo-relative path, idempotent, ignores the two release_hook positional args, never writes pyproject.toml) plus tests/test_sync_version.py; ran it once so the two consistency guards are green again (35 passed with PYTHONPATH=src, ruff clean on new files). Owner still needs to record the release_hook command `python3 tools/sync-version.py` in ~/.config/relay/relay.toml.
Friction: ruff flagged shebang/executable-bit and subprocess check= on first pass; fixed. Context-budget check not run (short unit).
refactor: none needed -- new standalone script, nothing existing to clean up.

## 2026-11-03 14:12 -- executor (sonnet, relay-loop)

id:bed9 shipped tools/sync-version.py (release_hook propagator) + tests; version drift re-synced, 35 passed [id:bed9]

## 2026-11-03 14:45 -- reviewer (claude-opus-5, fable-standin, relay-loop)

review: id:bed9 verified green (tools/sync-version.py rewrites exactly the 3 ARCHITECTURE-D5 sites, idempotent, never writes pyproject.toml; new test only, no spec weakened, gaming-scan clean) but the guard was RED at HEAD for the THIRD time -- 76d3d74 bumped pyproject.toml to 0.6.0 after the close in the same integrate; re-synced with the shipped propagator (c34f9af, 35 passed, ruff clean); SKIPPED-TIER: BDD (7 @manual scenarios, no runner, needs a live notmuch db); ROADMAP drained, needs a handoff [id:bed9,0387] [id:bed9,0387]
