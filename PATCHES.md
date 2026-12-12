# PATCHES (fork-local)

`patched` = upstream `Soju06/codex-lb` `main` + the upstream PRs below (one `git merge --no-ff` each, in this order) + the fork-local commits listed at the end. `main` in this fork is kept identical to upstream `main`.

Base: upstream main `e1edb7612a6752ed065e5330eb5496d54decb8c5` (built 2026-12-10).

Rebuild (weekly sync): fast-forward `main` to upstream; reset `patched` to `main`; for each row, `git fetch upstream pull/N/head` and `git merge --no-ff` with message `Merge upstream PR #N: <title>` + PR URL (drop rows merged/closed upstream; re-review any PR whose head sha changed); cherry-pick the fork-local commits; update this file.

Never merge upstream PR #2625 (adds an unauthenticated `/backend-api/wham/usage` and a `/backend-api/*` GET relay).

## Upstream PRs

| # | PR | Title | Head SHA merged | Conflict resolution |
|---|---|---|---|---|
| 1 | [#2790](https://github.com/Soju06/codex-lb/pull/2790) | feat(proxy): let fresh requests spend usage-draining burn_first accounts | `dbf99b1a05e54ef7c66d19bcec6bf3293b67ad40` | clean |
| 2 | [#2775](https://github.com/Soju06/codex-lb/pull/2775) | fix(api-keys): expire stale samples in the /v1/usage aggregate | `32c86e636fb7c55046b7be77d97b09438ef7baec` | clean |
| 3 | [#2768](https://github.com/Soju06/codex-lb/pull/2768) | fix(proxy): retain anchors for tool-output continuations | `e95f4da287e566d6cc8484b7a45e585c8d6607c0` | clean |
| 4 | [#2591](https://github.com/Soju06/codex-lb/pull/2591) | fix(proxy): preserve required-owner WebSocket connect errors | `7b45c773f1c9b2edd3da2b2d209c16563e4e820b` | .all-contributorsrc conflict: kept patched side |
| 5 | [#2749](https://github.com/Soju06/codex-lb/pull/2749) | fix(proxy): allow output.encrypted_content in Responses API | `88d4ea6e2c6129f0ff5311d3af4df4b945bd947f` | clean |
| 6 | [#2731](https://github.com/Soju06/codex-lb/pull/2731) | fix(proxy): do not replay an unknown WebSocket anchor's delta without the anchor | `0ee9c464b41b10688347a8206e1d42b4db99626f` | .all-contributorsrc conflict: kept patched side |
| 7 | [#2486](https://github.com/Soju06/codex-lb/pull/2486) | fix(balancer): admit a hard continuity owner serving its own transient backoff | `b4898bc44b33b2664bd97e3e697510154dc9654a` | conflict with #2790: kept both `require_unambiguous_account` and `owner_restricted_selection` (UnboundSelectionRequest field + call site) |
| 8 | [#2789](https://github.com/Soju06/codex-lb/pull/2789) | fix(proxy): don't raise when a websocket client leaves before its connect failure is sent | `119b160e089fb3c5a80223a3d62da7079988125b` | clean |
| 9 | [#2423](https://github.com/Soju06/codex-lb/pull/2423) | fix(proxy): reject a dead client anchor instead of asking for a retry | `0f1222c9f3e83ce5918251e77fdf7603a2c3777c` | clean |
| 10 | [#2403](https://github.com/Soju06/codex-lb/pull/2403) | feat(proxy): classify usage-limit rejections and answer pool-walk exclusion | `66fa23ef3f63202db2cc02b35ca6b8ae36e05c7b` | clean |
| 11 | [#2786](https://github.com/Soju06/codex-lb/pull/2786) | fix(proxy): preserve absent retry cooldowns on HTTP bridge reload | `80fe41aa32e9d669499039635e871d5724c49553` | clean |
| 12 | [#2747](https://github.com/Soju06/codex-lb/pull/2747) | fix(http-bridge): parse multi-line upstream websocket frames | `434ae0864d622981f5da3b5b4d79b8b184af3022` | clean — **reverted on 2026-12-12**: closed upstream unmerged, superseded by #2530 (see below); drop this row at the next rebuild |
| 13 | [#2640](https://github.com/Soju06/codex-lb/pull/2640) | fix(usage): lift the 429 cooldown after an upstream-confirmed reset credit | `036bd44c82d15ead900f845a8d8415c308d409f1` | clean |
| 14 | [#2764](https://github.com/Soju06/codex-lb/pull/2764) | fix(proxy): preserve WebSocket receive error provenance | `6580b186cc68d3a5a4650168d8eb84ca54c8662c` | clean |
| 15 | [#2783](https://github.com/Soju06/codex-lb/pull/2783) | fix(proxy): retain all scoped compact owner candidates | `3f9f629673fb758ac324ec3b48ddf5c16bb0a398` | clean |
| 16 | [#2317](https://github.com/Soju06/codex-lb/pull/2317) | fix(proxy): align compact budget with responses stream | `c7100bcaa5b502e2742e9972ac703e30fdfe95f2` | clean |
| 17 | [#2048](https://github.com/Soju06/codex-lb/pull/2048) | fix(proxy): preserve exhausted sticky failover | `792b2fcc8c926c870b88f4e9d1aeae581c907878` | clean |
| 18 | [#2531](https://github.com/Soju06/codex-lb/pull/2531) | fix(proxy): normalize parallel_tool_calls for Responses-Lite upstream | `b68dc255c6d957146eaeae476775a9c79cbd6d47` | .all-contributorsrc conflict: kept patched side. Merged upstream 2026-12-12 as `ce8ac81`, whose final head `523de2d` adds legacy-fingerprint matching for anchored Lite retries; that squash commit is cherry-picked on top (see below) |
| 19 | [#2555](https://github.com/Soju06/codex-lb/pull/2555) | fix(http-bridge): leave the terminal append running at its bound | `68ccfd3c19721602c6d82b1ac31fd59b573d25cf` | .all-contributorsrc conflict: kept patched side |
| 20 | [#2701](https://github.com/Soju06/codex-lb/pull/2701) | fix(egress): enable TCP and HTTP/2 keepalive in native client pool | `ec9df9ad43de54188764cc0b83e567cc2adf30fc` | clean |
| 21 | [#2503](https://github.com/Soju06/codex-lb/pull/2503) | fix(http-bridge): keep replayed history images on the bridge | `708b1550f0aedc0a83a91a0f17128713a62ef1a6` | clean |
| 22 | [#2439](https://github.com/Soju06/codex-lb/pull/2439) | fix(proxy): preserve upstream quota reset metadata on terminal errors | `43395971bf20935a58f5d3d4b013053ef3164478` | clean |
| 23 | [#2280](https://github.com/Soju06/codex-lb/pull/2280) | fix(proxy): preserve newer retry state during scheduled cleanup | `dacf55b68ecc302ff8e0def937376e6927b322de` | clean |
| 24 | [#2639](https://github.com/Soju06/codex-lb/pull/2639) | fix(oauth): map auth-server transport failures to OAuthError | `08af42e3e1f036de79ee117a4ae0f4c3994ab3c9` | clean |
| 25 | [#2638](https://github.com/Soju06/codex-lb/pull/2638) | fix(accounts): recognize the promax plan with Pro-equivalent capacity | `51021bc40dc9335a27aed3d7d95041f8177ca830` | .all-contributorsrc conflict: kept patched side |

## Evaluated but not merged

| PR | Title | Head SHA evaluated | Reason |
|---|---|---|---|
| [#2583](https://github.com/Soju06/codex-lb/pull/2583) | fix(proxy): retire a policy-excluded continuity owner that cannot return in time | `f2f1016341ddfa8909e9bf4b22d7b44fa742b770` | breaks upstream main's existing `tests/integration/test_http_responses_bridge.py::test_http_bridge_usage_limit_preserves_reset_and_retires_unavailable_owner` (4/4 params return 502 instead of 200; added to main by #2626 after this PR's base). Reproduced deterministically on main + #2583 alone; main passes. Re-check once the PR is rebased. |
| [#2633](https://github.com/Soju06/codex-lb/pull/2633) | fix(health): authorize internal drain from raw socket peer | `e1b11e17368647a7486227ffcd6eb20e5fd29235` | its own change to `app/modules/health/api.py` (require a loopback raw socket peer) makes upstream main's existing `tests/unit/test_drain_persistence_status.py` fail (14 tests get 403 and some hang): reproduced on main + #2633 alone. Re-check when upstream updates it. |

## Upstream main commits cherry-picked (2026-12-12)

Already merged upstream, so the next rebuild on a newer upstream `main` drops these rows.

| Commit | Upstream PR | Note |
|---|---|---|
| `ce8ac81f3` | [#2531](https://github.com/Soju06/codex-lb/pull/2531) fix(proxy): normalize parallel_tool_calls for Responses-Lite upstream | Final version of row 18 (adds pre-deploy Lite fingerprint matching). Conflict in `tests/integration/test_responses_lite_parallel_tools.py`: took upstream's file (keeps both tests). |
| revert of row 12 | [#2747](https://github.com/Soju06/codex-lb/pull/2747) | Closed upstream unmerged; same bug fixed by #2530. |
| `8bf93b927` | [#2530](https://github.com/Soju06/codex-lb/pull/2530) fix(http-bridge): parse multiline websocket JSON messages | Applied after reverting #2747. Conflicts in `upstream_events.py`, `test_native_websocket_events.py`, `test_http_bridge_cancel_drain.py`: took #2530's side (`parse_websocket_event_payload` replaces `parse_sse_data_json_text`). The resolution initially dropped the `bridge_parser_session` fixture; restored in a follow-up test commit. |

## Fork-local commits (not upstream)

| Commit subject | Purpose |
|---|---|
| fork: make anonymous telemetry opt-in (off unless explicitly enabled) | `resolve_consent()` returns inactive for an undecided deployment, so nothing is sent to the telemetry endpoint unless the dashboard consent is "enabled" or `CODEX_LB_TELEMETRY_ENABLED=true`. Tests adjusted. |
| fix(proxy): normalize namespace tools for resumed Responses-Lite sessions | Replayed `additional_tools` selects Lite even when the new client catalog contains active top-level namespaces. Mirror Codex's Lite serializer by moving that catalog into a leading `additional_tools` item, preserving namespace/name routing and deferred replay tools. Omit unsupported hosted tools from both catalogs. Standalone fork branch `fix/lite-namespace-tools` is based on upstream `main`. |
| docs: add PATCHES.md listing integrated upstream PRs and fork-local patches | This file. |
