# PATCHES (fork-local)

`patched` = upstream `Soju06/codex-lb` `main` + the upstream PRs below, if any (one `git merge --no-ff` each, in this order) + the fork-local commits listed at the end. `main` in this fork is kept identical to upstream `main`.

Base: upstream main `42fec2a294d12088ec22a20ed4b8f00ea21e5a06` (2026-12-25 15:46 UTC). Rebuilt 2026-12-28. Previous head: branch and tag `patched-20261224` (`f7e0f1c65`, base `bd03e2647`).

Rebuild (weekly sync): fast-forward `main` to upstream; reset `patched` to `main`; for each row, `git fetch upstream pull/N/head` and `git merge --no-ff` with message `chore(fork): merge upstream PR #N: <title>` + PR URL (drop rows merged/closed upstream; re-review any PR whose head sha changed); cherry-pick the fork-local commits; update this file.

Never merge upstream PR #2625 (adds an unauthenticated `/backend-api/wham/usage` and a `/backend-api/*` GET relay).

## Upstream PRs

No additional PRs. Four changes since `bd03e2647`:

- #2869 replaces historical inline audio and large inline files (>64 KiB) with notices. If a long turn still exceeds the size limit, it can trim older tool results while keeping the last four items, current user attachments and agent-control results.
- #2870 lets dashboard operators find, test and import NordVPN HTTPS proxies and optionally create a pool in the same operation.
- #2871 makes Python secure WebSocket connections use the same system and certifi trust roots as HTTP, avoiding certificate failures when a root is missing from the system store.
- #2872 returns 503 rather than an empty 200 to native Codex when the bridge retry circuit refuses a request before sending it upstream.

No new Alembic revisions. #2869 touches the Lite client and quota service files but not tool declarations or serving-account quota reporting. With only the fork tests added, plain `42fec2a29` failed eight Lite cases and four quota cases. Keep both fixes and the explicit telemetry notice, which upstream still lacks.

### Earlier rebuilds

Upstream #2867 correlates late bridge replies with their original requests. It also touches the service facade but does not change quota reporting.

No additional PRs. Since `8dcf2562`, #2855 recovers portable history on failover, #1528 reserves account quota by window, and #2817 caps individual keys relative to pool capacity. They share bridge streaming, API or service files with the quota patch but do not correct the serving account's quota report. Plain main still fails the quota and Lite regressions and lacks the explicit off-until-enabled and dashboard notice. Keep all three patches.

Also included: #2852 (opt-in transcript capture, not recovery), #2866 (warm-up request and prompt changes), #2864 (WSS_PROXY docs), #2863 (pricing and client version), #2856–2862 (dependencies). Eight new Alembic revisions: account limits, window overrides, pool share and five merge revisions.

Merged upstream before the 2026-12-20 base (rows dropped 2026-12-21; each merged at the head the fork had merged): #2775 (`bdada0db5`), #2768 (`7de96a0bd`), #2786 (`49ec54b49`), #2764 (`a2d0ac95a`), #2783 (`e7de3408f`).

Upstream changes since the previous base `211bfb790` (57 commits, 2026-12-21 rebuild):

- Account failover and routing: #2332 (an account-local `model_not_found` now tries another eligible account before any output; all-reject returns the original 404), #2815 (`reauth_required` accounts with `token_expired` are no longer routed even when their stored JWT is still valid; sticky mappings move off them), #2850 (a `401 token_revoked` stream error now reliably marks the account unroutable; fixes a detached-row crash), #2849 (a failed forced refresh on a required bridge owner returns the original 401 instead of an unhandled error), #2813 (an open stream lease adds about one percentage point of pressure instead of saturating an account to 100%), #2784 / #2785 (HTTP Responses continuations stay on their subscription owner when a model source is enabled or disabled).
- New features: #2102 (native Codex history and notes routes across an account pool, plus a per-key "Experimental Astra notes" option, default off; new tables), #1938 (passphrase-encrypted multi-account export/import on the Accounts page), #2809 (`persistent` reasoning effort, sent as `disabled` on the wire), #2810 (`GET /v1/models/{model_id}`), #2848 (non-streaming Codex `gpt-image-2` requests go straight to the ChatGPT Images API).
- API-key limits: #2778 (credit limits are now charged at token credit prices and enforced; credit counters become fixed-point by migration), #2847 (the reservation grows when the HTTP bridge injects `previous_response_id`), #2775 (expired samples no longer inflate `/v1/usage`).
- Request shaping: #2816 (`developer` messages stay in `input` instead of moving to `instructions`, so chained turns keep them), #2819 (replayed completed outputs are trimmed when the proxy injects `previous_response_id`), #1952 (tool-search call/output pairs survive account-neutral replay), #2779 (omitted chat tool `strict` becomes `false`), #2732 (inline images up to 5 MB ride the HTTP bridge; larger ones get 400 `payload_too_large`), #2846 (size errors name hosted computer screenshots), #2763 (cold-start model catalog includes Astra `model_messages`).
- HTTP bridge and WebSocket robustness: #2768, #2786, #2764, #2783 (formerly merged here), #2771 (quarantine overflow reserve per session key), #2818 (retiring/closed bridge refusals return 502 before streaming and are retried once on a fresh bridge), #2820 (no endless `previous_response_owner_unavailable` after same-account anchor abandonment), #2827 (busy bridge replaced on unanchored full-history steer), #2830 (idle bridge websockets rotated after 50 minutes; reader self-cancel fix), #2831 (stale `anchor_abandoned` tombstones no longer cause 60 s of 404s), #2853 (submit cleanup always releases the half-open probe), #2782 / #2845 (native egress: large messages split across IPC; send timeouts scale with payload and abort).
- Other: #2814 (staggered idle warm-up no longer starves unstarted windows), #2811 (accounts list scrollbar), #2812 / #2780 (CodeQL/Trivy fixes, Docker apt/passwd upgrades), #2854 / #2787 / #2769 / #2770 (docs and OpenSpec proposals only), #2844 / #2851 (pricing and Codex version metadata), dependabot bumps (Python minor/patch group, cryptography 51, ty 1.4, frontend i18next/react-i18next/jest-dom and minor group, CI actions, uv image).
- Alembic: #2102 adds `20260905_120000_add_codex_context_ownership` (tables `codex_context_sessions`, `codex_context_participants`) and `20260923_000000_add_api_key_astra_notes` (`api_keys.auto_enable_astra_notes`, default false); #1938 adds `20260828_010000_add_accounts_email_lower_index` (index on `lower(accounts.email)`); #2778 adds `20261219_000000_scale_api_key_credit_counters` (multiplies credit counters by 10^8, adds `api_key_usage_reservations.credit_service_tier`; refuses to run while credit reservations are pending); plus merge-only revisions. Single head after upgrade.

Overlap with the fork-local commits: #2332, #2102, #2815, #2819, #2784, #2778, #2775, #2809 and #2810 touch the same files as the pooled-quota commit (`proxy/api.py`, streaming mixin, bridge streaming, `proxy/service.py`) and #2332 / #2102 touch `core/clients/proxy.py` with the Responses-Lite commit, but none changes the same behaviour: on plain `8dcf2562b` the pooled-quota regression tests (4) and the Lite namespace tests (8) still fail. Both commits are carried; the only conflict was an import line in `tests/integration/test_codex_usage_api.py`.

Earlier history: rows merged upstream before the 2026-12-13 base: #2423 #2403 #2790 #2591 #2749 #2731 #2486 #2789 #2640 #2317 #2048 #2531 #2555 #2701 #2503 #2439 #2280 #2639 #2638 #2530 #2747 #2583 #2633. Upstream commits in earlier bases are listed in the git history of this file.

## Fork-local commits (not upstream)

| Commit subject | Purpose |
|---|---|
| chore(fork): retain the explicit telemetry opt-in notice for schema v2 | #2377 changed the dialog; #2294 now makes undecided consent inactive by default. Keep the fork notice and documentation only, with upstream v2 gates and regression tests unchanged. Dashboard choice takes precedence over an explicit environment setting. |
| fix(proxy): normalize namespace tools for resumed Responses-Lite sessions | Replayed `additional_tools` selects Lite even when the new client catalog contains active top-level namespaces. Mirror Codex's Lite serializer by moving that catalog into a leading `additional_tools` item, preserving namespace/name routing and deferred replay tools. Omit unsupported hosted tools from both catalogs. Not covered upstream (#2724 only touches the model-source catalog). Standalone fork branch `fix/lite-namespace-tools` is rebased on upstream `main`. Still needed on the 2026-12-20 base (#2816/#2819/#2809/#2810 do not touch tool declarations). |
| docs: add PATCHES.md listing integrated upstream PRs and fork-local patches | This file. |
| fix(proxy): report pooled quota for the serving weekly-only account | From tasks 145/147. When the serving account is a weekly-only plan with remaining weekly quota while the pooled 5h primary window shows 100%, drop the pooled `x-codex-primary-*` headers for that response and the 5h primary window from the usage payload, so Codex does not stop on a quota that does not apply. Tests: `tests/unit/test_rate_limit_cache.py`, `tests/integration/test_responses_quota.py`, `tests/integration/test_codex_usage_api.py`. 2026-12-14 rebuild: routes the streaming call through the service facade and threads the clock into `present()` so the proxy architecture ratchets (`streaming_mixin_lines`, raw clock sites) pass again. 2026-12-21 rebuild: still needed (its tests fail on plain upstream); the response evidence is recorded from the account that actually streams output, so #2332 model-rejection failover and #2815/#2850 routing blocks stay consistent (only `ACTIVE` weekly-only accounts count). |
