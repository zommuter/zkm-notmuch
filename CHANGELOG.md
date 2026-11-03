# Changelog

<!-- DERIVED at relay integrate from existing relay state (report.summary + worked ids) by
     relay/scripts/changelog-append.sh (id:b8fa). Newest release first; never hand-edit or
     reorder past buckets. RELEASE-bucketed by version (## vX.Y.Z — DATE): the reviewer's bump
     at integrate (id:e647) supplies the version. Started from now; history is NOT backfilled
     (per-close tags are unrecoverable). Design: dotclaude-skills
     docs/meeting-notes/2026-07-17-1541-semver-trigger-and-fleet-changelog.md (D2/D4). -->

## v0.6.1 -- 2026-11-03

- review: id:bed9 verified green (tools/sync-version.py rewrites exactly the 3 ARCHITECTURE-D5 sites, idempotent, never writes pyproject.toml; new test only, no spec weakened, gaming-scan clean) but the guard was RED at HEAD for the THIRD time -- 76d3d74 bumped pyproject.toml to 0.6.0 after the close in the same integrate; re-synced with the shipped propagator (c34f9af, 35 passed, ruff clean); SKIPPED-TIER: BDD (7 @manual scenarios, no runner, needs a live notmuch db); ROADMAP drained, needs a handoff [id:bed9,0387] (id:bed9,0387)

## v0.6.0 -- 2026-11-03

- id:bed9 shipped tools/sync-version.py (release_hook propagator) + tests; version drift re-synced, 35 passed (id:bed9)

## v0.5.1 -- 2026-11-03

- review: id:0387 verified green (3 version literals only, no test touched, no superset of ARCHITECTURE D5) but the guard is RED again at HEAD -- d1a1238 bumped pyproject.toml alone 25 s AFTER the close in the SAME integrate, so no hand re-sync can close green; promoted [ROUTINE] id:bed9 (tools/sync-version.py, release_hook contract) instead of a second re-sync; 33 passed/1 failed with PYTHONPATH=src, ruff clean, BDD tier SKIPPED (7 @manual scenarios, no runner) (id:0387,bed9)

## v0.5.0 -- 2026-11-03

- id:0387: plugin.yaml x2 and PLUGIN_VERSION synced to 0.4.2 (pyproject value); 34 passed (id:0387)

## v0.4.2 -- 2026-11-03

- review: id:0eb9 verified green (diff exactly as specced, no superset); found v0.4.1 bump reached only pyproject.toml, leaving plugin.yaml x2 + PLUGIN_VERSION at 0.4.0 and test_version_sync_across_declaration_sites RED since 2026-10-23 -- promoted [ROUTINE] id:0387; contract pointer v26->v28; 33 passed / 1 failed, BDD tier wholly @manual; 2 new REVIEW_ME boxes + inbox routed:7b8d (id:0eb9,0387)

## v0.4.1 -- 2026-10-23

- handoff C1-C4: contract pointer v6->v26 + stale status line dropped, surface id:9023 laned [INPUT - access] @manual (public-remote push is owner-only), new [ROUTINE] id:0eb9 (duplicated dev dep declaration) with 3 verified-RED specs, 2 @manual BDD scenarios for the f103 retraction journey, 1 REVIEW_ME box; 31 green / 3 expected-red (id:9023,0eb9)
