from __future__ import annotations

import time
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass

import anyio

from app.core.usage.refresh_policy import USAGE_REFRESH_INTERVAL_SECONDS


class PooledHeaders(dict[str, str]):
    def __init__(self, headers: dict[str, str], weekly_resets: dict[str, int]) -> None:
        super().__init__(headers)
        self.weekly_resets = weekly_resets


@dataclass(slots=True)
class ResponseQuotaEvidence:
    account_id: str | None = None

    def present(self, headers: dict[str, str], now: float) -> dict[str, str]:
        if (
            isinstance(headers, PooledHeaders)
            and self.account_id is not None
            and headers.weekly_resets.get(self.account_id, 0) > now
            and headers.get("x-codex-primary-window-minutes") == "300"
            and headers.get("x-codex-primary-used-percent") == "100.0"
            and headers.get("x-codex-secondary-window-minutes") == "10080"
        ):
            return {key: value for key, value in headers.items() if not key.startswith("x-codex-primary-")}
        return headers


response_quota: ContextVar[ResponseQuotaEvidence | None] = ContextVar("response_quota", default=None)


def observe_response_account(account_id: str, event_type: str | None) -> None:
    evidence = response_quota.get()
    if evidence is not None and event_type in ("response.created", "response.completed"):
        evidence.account_id = account_id


class RateLimitHeadersCache:
    def __init__(self) -> None:
        self._cached_headers: dict[str, str] | None = None
        self._cached_at = 0.0
        self._lock = anyio.Lock()

    async def get(
        self,
        compute: Callable[[], Awaitable[dict[str, str]]],
    ) -> dict[str, str]:
        ttl = USAGE_REFRESH_INTERVAL_SECONDS
        now = time.monotonic()
        if self._cached_headers is not None and now - self._cached_at < ttl:
            return self._cached_headers

        async with self._lock:
            now = time.monotonic()
            if self._cached_headers is not None and now - self._cached_at < ttl:
                return self._cached_headers

            headers = await compute()
            self._cached_headers = headers
            self._cached_at = now
            return headers

    async def invalidate(self) -> None:
        async with self._lock:
            self._cached_headers = None
            self._cached_at = 0.0


_rate_limit_headers_cache = RateLimitHeadersCache()


def get_rate_limit_headers_cache() -> RateLimitHeadersCache:
    return _rate_limit_headers_cache
