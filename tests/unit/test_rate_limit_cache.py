from __future__ import annotations

import pytest

import app.modules.proxy.rate_limit_cache as rate_limit_cache_module
from app.modules.proxy.rate_limit_cache import RateLimitHeadersCache

pytestmark = pytest.mark.unit


def test_response_quota_requires_current_serving_evidence(monkeypatch):
    monkeypatch.setattr(rate_limit_cache_module.time, "time", lambda: 100)
    headers = rate_limit_cache_module.PooledHeaders(
        {
            "x-codex-primary-window-minutes": "300",
            "x-codex-primary-used-percent": "100.0",
            "x-codex-primary-reset-at": "150",
            "x-codex-secondary-window-minutes": "10080",
            "x-codex-secondary-used-percent": "9.5",
            "x-codex-secondary-reset-at": "500",
        },
        {"weekly": 200, "elapsed": 100},
    )
    evidence = rate_limit_cache_module.ResponseQuotaEvidence()
    token = rate_limit_cache_module.response_quota.set(evidence)
    try:
        for owner, event in [
            ("weekly", "response.failed"),
            ("elapsed", "response.created"),
            ("team", "response.completed"),
        ]:
            rate_limit_cache_module.observe_response_account(owner, event)
            assert evidence.present(headers) is headers
        rate_limit_cache_module.observe_response_account("weekly", "response.created")
        assert evidence.present(headers) == {key: value for key, value in headers.items() if "secondary" in key}
        assert evidence.present({}) == {}
        assert rate_limit_cache_module.ResponseQuotaEvidence().present(headers) is headers
        assert headers["x-codex-primary-reset-at"] == "150"
        monkeypatch.setattr(rate_limit_cache_module.time, "time", lambda: 200)
        assert evidence.present(headers) is headers
    finally:
        rate_limit_cache_module.response_quota.reset(token)


@pytest.mark.asyncio
async def test_cache_hit_within_ttl(monkeypatch: pytest.MonkeyPatch) -> None:
    state = {"now": 100.0, "calls": 0}
    monkeypatch.setattr(rate_limit_cache_module.time, "monotonic", lambda: state["now"])

    cache = RateLimitHeadersCache()

    async def compute() -> dict[str, str]:
        state["calls"] += 1
        return {"x-header": f"v{state['calls']}"}

    first = await cache.get(compute)
    second = await cache.get(compute)
    assert first is second
    assert state["calls"] == 1
    assert first == {"x-header": "v1"}


@pytest.mark.asyncio
async def test_cache_recompute_after_ttl_expiry(monkeypatch: pytest.MonkeyPatch) -> None:
    state = {"now": 100.0, "calls": 0}
    monkeypatch.setattr(rate_limit_cache_module.time, "monotonic", lambda: state["now"])

    cache = RateLimitHeadersCache()

    async def compute() -> dict[str, str]:
        state["calls"] += 1
        return {"x-header": f"v{state['calls']}"}

    first = await cache.get(compute)
    assert state["calls"] == 1

    state["now"] = 161.0  # past 60s TTL
    second = await cache.get(compute)
    assert second is not first
    assert state["calls"] == 2
    assert second == {"x-header": "v2"}


@pytest.mark.asyncio
async def test_cache_recompute_after_invalidate(monkeypatch: pytest.MonkeyPatch) -> None:
    state = {"now": 100.0, "calls": 0}
    monkeypatch.setattr(rate_limit_cache_module.time, "monotonic", lambda: state["now"])

    cache = RateLimitHeadersCache()

    async def compute() -> dict[str, str]:
        state["calls"] += 1
        return {"x-header": f"v{state['calls']}"}

    first = await cache.get(compute)
    assert state["calls"] == 1

    await cache.invalidate()
    second = await cache.get(compute)
    assert second is not first
    assert state["calls"] == 2
    assert second == {"x-header": "v2"}
