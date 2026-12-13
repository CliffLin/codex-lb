# PATCHES (fork-local)

`patched` = upstream `Soju06/codex-lb` `main` + the upstream PRs below (one `git merge --no-ff` each, in this order) + the fork-local commits listed at the end. `main` in this fork is kept identical to upstream `main`.

Base: upstream main `211bfb790a27f4d600e0e0ae137fe5315ccaa9d0` (frozen checkpoint 2026-12-14 18:44Z; built 2026-12-15). Previous `patched` head kept as tag and branch `patched-20261214` (`706b85eab`, base `834d27435`); older: `patched-20261213` (`495495a1e`, base `41b484207`), `patched-20261212` (`d53634f3f`, base `e1edb7612`).

Rebuild (weekly sync): fast-forward `main` to upstream; reset `patched` to `main`; for each row, `git fetch upstream pull/N/head` and `git merge --no-ff` with message `chore(fork): merge upstream PR #N: <title>` + PR URL (drop rows merged/closed upstream; re-review any PR whose head sha changed); cherry-pick the fork-local commits; update this file.

Never merge upstream PR #2625 (adds an unauthenticated `/backend-api/wham/usage` and a `/backend-api/*` GET relay).

## Upstream PRs

| # | PR | Title | Head SHA merged | Review / resolution |
|---|---|---|---|---|
| 1 | [#2775](https://github.com/Soju06/codex-lb/pull/2775) | fix(api-keys): expire stale samples in the /v1/usage aggregate | `d05f0dfdd927447f76eade8d312791de87110b89` | Re-verified 2026-12-15: still open, head unchanged; clean merge. Expiry and window filtering stay scoped to the aggregate. |
| 2 | [#2768](https://github.com/Soju06/codex-lb/pull/2768) | fix(proxy): retain anchors for tool-output continuations | `aeb3a485d6e0ddf6f24efba1be04ef476ea3685e` | Re-verified 2026-12-15: still open, head unchanged; clean merge. Retains tool-output anchors; updates fail-closed resend tests. |
| 3 | [#2786](https://github.com/Soju06/codex-lb/pull/2786) | fix(proxy): preserve absent retry cooldowns on HTTP bridge reload | `e081a2dd05592166de387850ce81899751c027f3` | Re-verified 2026-12-15: still open, head unchanged; clean merge. Upstream #1962 handles reads; the PR preserves zero on writes without replacing elapsed-cooldown handling. |
| 4 | [#2764](https://github.com/Soju06/codex-lb/pull/2764) | fix(proxy): preserve WebSocket receive error provenance | `6580b186cc68d3a5a4650168d8eb84ca54c8662c` | Re-verified 2026-12-15: still open, head unchanged; clean merge. |
| 5 | [#2783](https://github.com/Soju06/codex-lb/pull/2783) | fix(proxy): retain all scoped compact owner candidates | `b778a423814bcc9d4a765a95673daf3433c60488` | Re-reviewed 2026-12-14 (head changed from `3f9f62967`): now tests and OpenSpec only, no `app/` code. It specifies and tests the #1905 owner-miss behaviour on main (known turn-state owner wins, sole scoped candidate required, zero/multiple candidates settle the reservation and return 502 `previous_response_owner_unavailable`, forwarded receiver keeps origin cleanup). No conflict with #1905 ownership; clean merge. |

Upstream commits since the previous base `834d27435` (2026-12-15): #2828 (stale-anchor replay generation suppression marked as a local pre-dispatch refusal), #2822 (`ccodex-internal` originator treated as a native Codex client), #2824 (omitted chat tool `strict` defaults to false), #2829 (subscription expiry and seller URL shown/sortable in the accounts UI; adds migration `20261214_010000_add_account_subscription_info`, two nullable `accounts` columns), #2821 (reset-credits store seeded from `/wham/usage` payloads). #2821 only touches the reset-credits store, accounts service and usage updater; it shares no code with the fork-local pooled-quota reporting commit (proxy rate-limit headers and usage payload windows), whose regression tests pass on this base.

Earlier (2026-12-14 base): #2806 (allowlisted Codex shell-command models in `/v1/models`) and #2803 (`reset_drain` buckets weekly resets by hour).

Merged upstream before the 2026-12-13 base (rows dropped then): #2423 #2403 #2790 #2591 #2749 #2731 #2486 #2789 #2640 #2317 #2048 #2531 #2555 #2701 #2503 #2439 #2280 #2639 #2638 #2530, and #2747 (merged upstream as `db2cac6c4` before #2530 superseded its parser; the fork's revert is gone with the reset). Previously skipped #2583 and #2633 are now merged upstream too.

No upstream cherry-picks or reverts remain. All five merges were clean.

#2783 was skipped on 2026-12-13 at `3f9f62967` (app-code conflicts with #1905); its refreshed head `b778a4238` dropped the app changes and has been merged since 2026-12-14 (unchanged on 2026-12-15). Do not overwrite the #1905 source ownership checks if a later head adds app code again.

## Fork-local commits (not upstream)

| Commit subject | Purpose |
|---|---|
| chore(fork): retain the explicit telemetry opt-in notice for schema v2 | #2377 changed the dialog; #2294 now makes undecided consent inactive by default. Keep the fork notice and documentation only, with upstream v2 gates and regression tests unchanged. Dashboard choice takes precedence over an explicit environment setting. |
| fix(proxy): normalize namespace tools for resumed Responses-Lite sessions | Replayed `additional_tools` selects Lite even when the new client catalog contains active top-level namespaces. Mirror Codex's Lite serializer by moving that catalog into a leading `additional_tools` item, preserving namespace/name routing and deferred replay tools. Omit unsupported hosted tools from both catalogs. Not covered upstream (#2724 only touches the model-source catalog). Standalone fork branch `fix/lite-namespace-tools` is rebased on upstream `main`. |
| docs: add PATCHES.md listing integrated upstream PRs and fork-local patches | This file. |
| fix(proxy): report pooled quota for the serving weekly-only account | From tasks 145/147. When the serving account is a weekly-only plan with remaining weekly quota while the pooled 5h primary window shows 100%, drop the pooled `x-codex-primary-*` headers for that response and the 5h primary window from the usage payload, so Codex does not stop on a quota that does not apply. Tests: `tests/unit/test_rate_limit_cache.py`, `tests/integration/test_responses_quota.py`, `tests/integration/test_codex_usage_api.py`. 2026-12-14 rebuild: routes the streaming call through the service facade and threads the clock into `present()` so the proxy architecture ratchets (`streaming_mixin_lines`, raw clock sites) pass again. |
