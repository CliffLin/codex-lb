import json
import time

import pytest

from app.core.openai.model_registry import get_model_registry
from app.modules.proxy import load_balancer
from tests.integration.off_loop_test_client import off_loop_test_client
from tests.integration.test_codex_usage_api import (
    AccountsRepository,
    SessionLocal,
    UsageRepository,
    _make_account,
    get_proxy_service_for_app,
    proxy_module,
)
from tests.integration.test_http_responses_bridge import _FakeBridgeUpstreamWebSocket, _install_bridge_settings
from tests.integration.test_proxy_websocket_responses import (
    _FakeUpstreamMessage,
    _SequencedUpstreamWebSocket,
    _websocket_response_batch,
)


@pytest.mark.asyncio
async def test_bound_quota(async_client, app_instance, monkeypatch):
    reset = int(time.time()) + 3600
    async with SessionLocal() as session:
        for plan in ("team", "promax"):
            account = _make_account(plan, f"{plan}@example.com", plan_type=plan, chatgpt_account_id=plan)
            await AccountsRepository(session).upsert(account)
        usage = UsageRepository(session)
        await usage.add_entry("team", 100, window="primary", window_minutes=300, reset_at=reset)
        await usage.add_entry("team", 53.56074667, window="secondary", window_minutes=10080, reset_at=reset + 90000)
        await usage.add_entry("promax", 3, window="primary", window_minutes=10080, reset_at=reset + 90000)
    service = get_proxy_service_for_app(app_instance)
    service._remember_websocket_previous_response_owner(
        previous_response_id="resp_bound", api_key_id=None, account_id="team"
    )
    model = "gpt-6.3-astra"
    assert (await service.rate_limit_headers())["x-codex-primary-used-percent"] == "100.0"
    seen = []

    async def stream(payload, headers, access_token, account_id, **kwargs):
        seen.append(account_id)
        yield 'data: {"type":"response.completed","response":{"id":"resp_done","output":[]}}\n\n'

    monkeypatch.setattr(proxy_module, "core_stream_responses", stream)
    response = await async_client.post(
        "/backend-api/codex/responses",
        json=dict(model=model, instructions="hi", input=[], stream=True, previous_response_id="resp_bound"),
    )
    assert response.status_code == 200 and seen == ["team"]
    assert response.headers.get("x-codex-primary-used-percent") == "100.0"


@pytest.mark.asyncio
@pytest.mark.parametrize("weekly,bound", [(3, False), (100, False), (3, True), (4, True)])
async def test_mixed_ws_quota(app_instance, monkeypatch, weekly, bound):
    reset = int(time.time()) + 3600
    async with SessionLocal() as session:
        for plan, policy in [("team", "burn_first"), ("promax", "preserve")]:
            account = _make_account(plan, f"{plan}@example.com", plan_type=plan, chatgpt_account_id=plan)
            account.routing_policy = policy
            await AccountsRepository(session).upsert(account)
        usage = UsageRepository(session)
        await usage.add_entry(
            "team", 100 if weekly == 3 and not bound else 25, window="primary", window_minutes=300, reset_at=reset
        )
        await usage.add_entry("team", 9.59488, window="secondary", window_minutes=10080, reset_at=reset + 90000)
        await usage.add_entry("promax", weekly, window="primary", window_minutes=10080, reset_at=reset + 90000)
    event = {
        "type": "codex.rate_limits",
        "rate_limits": {
            "primary": {"used_percent": 100, "window_minutes": 300, "reset_at": reset},
            "secondary": {"used_percent": 9.59488, "window_minutes": 10080, "reset_at": reset + 90000},
        },
    }
    pro_serves = (weekly == 3 and not bound) or weekly == 4
    if pro_serves:
        event["rate_limits"] = {"primary": {"used_percent": weekly, "window_minutes": 10080, "reset_at": reset + 90000}}
    messages = _websocket_response_batch("resp_mock")
    messages.insert(1, _FakeUpstreamMessage("text", text=json.dumps(event)))
    upstream = _SequencedUpstreamWebSocket([], deferred_message_batches=[messages])
    seen = []

    async def open_socket(self, account, headers, **kwargs):
        seen.append(account.id)
        return upstream

    monkeypatch.setattr(proxy_module.ProxyService, "_open_upstream_websocket_with_budget", open_socket)
    body = dict(type="response.create", model="gpt-6.3-astra", input="hi", stream=True)
    async with off_loop_test_client(app_instance, client=("127.0.0.1", 50000)) as client:
        if bound:
            get_proxy_service_for_app(app_instance)._remember_websocket_previous_response_owner(
                previous_response_id="resp_bound", api_key_id=None, account_id="promax" if pro_serves else "team"
            )
            body["previous_response_id"] = "resp_bound"
        with client.websocket_connect(
            "ws://localhost/backend-api/codex/responses",
            headers={"session-id": "mock-session", "thread-id": "mock-thread"},
        ) as websocket:
            websocket.send_json(body)
            assert websocket.receive_json()["type"] == "response.created"
            received = websocket.receive_json()
            assert websocket.receive_json()["type"] == "response.completed"
    assert seen == ["promax" if pro_serves else "team"] and len(upstream.sent_text) == 1
    assert received == event


@pytest.mark.asyncio
@pytest.mark.parametrize("mode", ["bridge", "collect", "key", "model"])
async def test_mixed_quota_route(async_client, app_instance, monkeypatch, mode):
    reset = int(time.time()) + 3600
    async with SessionLocal() as session:
        for plan in ("team", "promax"):
            account = _make_account(plan, f"{plan}@example.com", plan_type=plan, chatgpt_account_id=plan)
            await AccountsRepository(session).upsert(account)
        usage = UsageRepository(session)
        await usage.add_entry("team", 100, window="primary", window_minutes=300, reset_at=reset)
        await usage.add_entry("team", 12, window="secondary", window_minutes=10080, reset_at=reset + 90000)
        await usage.add_entry("promax", 3, window="primary", window_minutes=10080, reset_at=reset + 90000)
    headers = {}
    if mode == "key":
        settings = await async_client.put(
            "/api/settings",
            json={
                "stickyThreadsEnabled": False,
                "preferEarlierResetAccounts": False,
                "totpRequiredOnLogin": False,
                "apiKeyAuthEnabled": True,
            },
        )
        assert settings.status_code == 200
        key = await async_client.post("/api/api-keys/", json={"name": "scoped", "assignedAccountIds": ["team"]})
        assert key.status_code == 200
        headers["Authorization"] = "Bearer " + key.json()["key"]
    if mode == "model":
        monkeypatch.setattr(load_balancer, "_mapped_model_has_registry_entry", lambda model: True)
        monkeypatch.setattr(get_model_registry(), "plan_types_for_model", lambda model: {"team"})
    seen = []

    async def connect(headers, access_token, account_id, **kwargs):
        seen.append(account_id)
        return _FakeBridgeUpstreamWebSocket()

    async def stream(payload, headers, access_token, account_id, **kwargs):
        seen.append(account_id)
        yield 'data: {"type":"response.completed","response":{"id":"resp_mixed","status":"completed","output":[]}}\n\n'

    if mode == "bridge":
        _install_bridge_settings(monkeypatch, enabled=True)
    monkeypatch.setattr(proxy_module, "connect_responses_websocket", connect)
    monkeypatch.setattr(proxy_module, "core_stream_responses", stream)
    response = await async_client.post(
        "/v1/responses", headers=headers, json={"model": "gpt-6.3-astra", "input": "hello", "stream": mode != "collect"}
    )
    if mode in {"key", "model"}:
        assert "promax" not in seen
        assert response.headers.get("x-codex-primary-used-percent") == "100.0"
    else:
        assert response.status_code == 200 and seen == ["promax"]
        assert "x-codex-primary-used-percent" not in response.headers
        if mode == "bridge":
            assert "resp_bridge" in response.text
