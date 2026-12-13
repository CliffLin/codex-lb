# PATCHES (fork-local)

`patched` = upstream `Soju06/codex-lb` `main` + the upstream PRs below (one `git merge --no-ff` each, in this order) + the fork-local commits listed at the end. `main` in this fork is kept identical to upstream `main`.

Base: upstream main `41b4842072bc56f6282b60f16a0419f9b134fa15` (built 2026-12-13). Previous `patched` head kept as tag and branch `patched-20261212` (`d53634f3f`, base `e1edb7612`).

Rebuild (weekly sync): fast-forward `main` to upstream; reset `patched` to `main`; for each row, `git fetch upstream pull/N/head` and `git merge --no-ff` with message `chore(fork): merge upstream PR #N: <title>` + PR URL (drop rows merged/closed upstream; re-review any PR whose head sha changed); cherry-pick the fork-local commits; update this file.

Never merge upstream PR #2625 (adds an unauthenticated `/backend-api/wham/usage` and a `/backend-api/*` GET relay).

## Upstream PRs

| # | PR | Title | Head SHA merged | Review / resolution |
|---|---|---|---|---|
| 1 | [#2775](https://github.com/Soju06/codex-lb/pull/2775) | fix(api-keys): expire stale samples in the /v1/usage aggregate | `d05f0dfdd927447f76eade8d312791de87110b89` | Re-reviewed: main sync; expiry and window filtering stay scoped to the aggregate. |
| 2 | [#2768](https://github.com/Soju06/codex-lb/pull/2768) | fix(proxy): retain anchors for tool-output continuations | `aeb3a485d6e0ddf6f24efba1be04ef476ea3685e` | Re-reviewed: retains tool-output anchors; updates fail-closed resend tests. |
| 3 | [#2786](https://github.com/Soju06/codex-lb/pull/2786) | fix(proxy): preserve absent retry cooldowns on HTTP bridge reload | `e081a2dd05592166de387850ce81899751c027f3` | Re-reviewed: upstream #1962 handles reads; the refreshed PR preserves zero on writes without replacing elapsed-cooldown handling. |
| 4 | [#2764](https://github.com/Soju06/codex-lb/pull/2764) | fix(proxy): preserve WebSocket receive error provenance | `6580b186cc68d3a5a4650168d8eb84ca54c8662c` | Clean. |

Merged upstream since the previous base (rows dropped 2026-12-13): #2423 #2403 #2790 #2591 #2749 #2731 #2486 #2789 #2640 #2317 #2048 #2531 #2555 #2701 #2503 #2439 #2280 #2639 #2638 #2530, and #2747 (merged upstream as `db2cac6c4` before #2530 superseded its parser; the fork's revert is gone with the reset). Previously skipped #2583 and #2633 are now merged upstream too.

No upstream cherry-picks or reverts remain. All four merges were clean.

Skipped [#2783](https://github.com/Soju06/codex-lb/pull/2783) (`3f9f62967`): conflicts in compact routing and tests with #1905. Main now queries scoped continuity owner candidates independently of routing eligibility and requires exactly one candidate for fallback. Do not overwrite the new source ownership checks.

## Fork-local commits (not upstream)

| Commit subject | Purpose |
|---|---|
| chore(fork): retain the explicit telemetry opt-in notice for schema v2 | #2377 changed the dialog; #2294 now makes undecided consent inactive by default. Keep the fork notice and documentation only, with upstream v2 gates and regression tests unchanged. Dashboard choice takes precedence over an explicit environment setting. |
| fix(proxy): normalize namespace tools for resumed Responses-Lite sessions | Replayed `additional_tools` selects Lite even when the new client catalog contains active top-level namespaces. Mirror Codex's Lite serializer by moving that catalog into a leading `additional_tools` item, preserving namespace/name routing and deferred replay tools. Omit unsupported hosted tools from both catalogs. Not covered upstream (#2724 only touches the model-source catalog). Standalone fork branch `fix/lite-namespace-tools` is rebased on upstream `main`. |
| docs: add PATCHES.md listing integrated upstream PRs and fork-local patches | This file. |
