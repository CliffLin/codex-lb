from __future__ import annotations

import json
from copy import deepcopy

import pytest

from app.core.clients import proxy
from app.core.openai.requests import ResponsesRequest
from app.core.types import JsonValue
from app.modules.proxy._service.response_create import _response_create_text

pytestmark = pytest.mark.unit

_OBJECT_SCHEMA: dict[str, JsonValue] = {"type": "object", "properties": {}}


def _function(name: str, **extra: JsonValue) -> dict[str, JsonValue]:
    return {"type": "function", "name": name, "description": name, "parameters": _OBJECT_SCHEMA, **extra}


def _namespace(name: str, *members: dict[str, JsonValue]) -> dict[str, JsonValue]:
    return {"type": "namespace", "name": name, "description": f"{name} tools", "tools": list(members)}


def _stale_additional_tools() -> dict[str, JsonValue]:
    """History item recorded by an earlier Responses-Lite turn (gpt-6.2-astra)."""
    return {
        "type": "additional_tools",
        "role": "developer",
        "tools": [
            _namespace("functions", _function("exec"), {"type": "custom", "name": "apply_patch"}),
            _namespace("clock", _function("now")),
            _namespace("collaboration", _function("spawn_agent"), _function("wait")),
        ],
    }


def _resumed_session_payload() -> dict[str, JsonValue]:
    """A non-Lite Codex client resuming a session whose history came from a Lite model."""
    return {
        "model": "gpt-6.3-astra",
        "instructions": "",
        "input": [
            _stale_additional_tools(),
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "hi"}]},
            {"type": "function_call", "namespace": "clock", "name": "now", "call_id": "c1", "arguments": "{}"},
            {"type": "function_call_output", "call_id": "c1", "output": "12:00"},
            {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "continue"}]},
        ],
        "tools": [
            _function("exec_command"),
            {"type": "custom", "name": "apply_patch", "format": {"type": "grammar"}},
            _namespace("clock", _function("now")),
            _namespace("collaboration", _function("spawn_agent"), _function("wait")),
            _namespace("mcp__docs", _function("search", defer_loading=False)),
            {"type": "web_search", "external_web_access": True},
            _function("view_image"),
        ],
        "tool_choice": "auto",
        "parallel_tool_calls": True,
        "reasoning": {"effort": "high"},
    }


def _lite_tool_types(tools: JsonValue) -> list[str]:
    assert isinstance(tools, list)
    return [str(tool["type"]) for tool in tools if isinstance(tool, dict)]


def test_lite_moves_rejected_top_level_tools_into_leading_additional_tools() -> None:
    payload = _resumed_session_payload()
    original = deepcopy(payload)

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)

    # Lite rejects every top-level declaration that is not function/custom/client tool_search.
    assert "tools" not in payload
    input_items = payload["input"]
    assert isinstance(input_items, list)
    leading = input_items[0]
    assert leading == {
        "type": "additional_tools",
        "role": "developer",
        "tools": [
            # Same layout as Codex's create_tools_json_for_responses_lite: function and
            # custom tools join the default namespace at the first one's position.
            {
                "type": "namespace",
                "name": "functions",
                "description": "",
                "tools": [
                    _function("exec_command"),
                    {"type": "custom", "name": "apply_patch", "format": {"type": "grammar"}},
                    _function("view_image"),
                ],
            },
            _namespace("clock", _function("now")),
            _namespace("collaboration", _function("spawn_agent"), _function("wait")),
            _namespace("mcp__docs", _function("search", defer_loading=False)),
        ],
    }
    # Replayed history, including the stale Lite catalog and namespaced calls, is untouched.
    assert input_items[1:] == original["input"]
    assert payload["tool_choice"] == "auto"
    assert payload["parallel_tool_calls"] is False
    assert payload["reasoning"] == {"effort": "high", "context": "all_turns"}

    once = deepcopy(payload)
    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)
    assert payload == once


def test_lite_merges_a_top_level_functions_namespace_and_keeps_its_description() -> None:
    payload: dict[str, JsonValue] = {
        "input": "hello",
        "tools": [
            _function("first"),
            _namespace("functions", _function("second")),
            _namespace("clock", _function("now")),
        ],
    }

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)

    assert "tools" not in payload
    assert payload["input"] == [
        {
            "type": "additional_tools",
            "role": "developer",
            "tools": [
                {
                    "type": "namespace",
                    "name": "functions",
                    "description": "functions tools",
                    "tools": [_function("first"), _function("second")],
                },
                _namespace("clock", _function("now")),
            ],
        },
        {"role": "user", "content": "hello"},
    ]


@pytest.mark.parametrize(
    "tools",
    [
        [_function("lookup")],
        [_function("lookup"), {"type": "custom", "name": "apply_patch"}],
        [{"type": "tool_search", "execution": "client", "description": "search", "parameters": _OBJECT_SCHEMA}],
        # Codex guardian replay: a fully deferred namespace only decodes historical calls.
        [_namespace("mcp__docs", _function("search", defer_loading=True))],
    ],
)
def test_lite_leaves_accepted_top_level_tools_unchanged(tools: list[JsonValue]) -> None:
    payload: dict[str, JsonValue] = {"input": [_stale_additional_tools()], "tools": tools}
    original = deepcopy(payload)

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)

    assert payload["tools"] == original["tools"]
    assert payload["input"] == original["input"]


def test_lite_keeps_deferred_namespace_at_top_level_while_moving_active_ones() -> None:
    deferred = _namespace("mcp__docs", _function("search", defer_loading=True))
    payload: dict[str, JsonValue] = {
        "input": [],
        "tools": [deferred, _namespace("clock", _function("now")), {"type": "tool_search", "execution": "server"}],
    }

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)

    assert payload["tools"] == [deferred]
    assert payload["input"] == [
        {
            "type": "additional_tools",
            "role": "developer",
            "tools": [_namespace("clock", _function("now"))],
        }
    ]


def test_lite_filters_hosted_tools_without_mutating_shared_replay() -> None:
    search = {"type": "tool_search", "execution": "client"}
    clock = _namespace("clock", _function("now"))
    catalog: dict[str, JsonValue] = {
        "type": "additional_tools",
        "role": "developer",
        "id": "at_1",
        "tools": [clock, search],
    }
    replay: list[JsonValue] = [{**catalog, "tools": [clock, {"type": "web_search"}, search]}]
    original = deepcopy(replay)
    payload: dict[str, JsonValue] = {"input": replay, "tools": [search, {"type": "image_generation"}]}

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=True)

    assert payload["input"] == [catalog]
    assert payload["tools"] == [search]
    assert replay == original


def test_non_lite_keeps_namespace_and_hosted_top_level_tools() -> None:
    payload = _resumed_session_payload()
    original = deepcopy(payload)

    proxy._finalize_responses_lite_reasoning_context(payload, responses_lite=False)

    assert payload == original


def test_response_create_for_resumed_lite_history_sends_only_lite_tool_declarations() -> None:
    request = ResponsesRequest.model_validate(_resumed_session_payload())

    sent = json.loads(_response_create_text(request, include_type_field=True, client_metadata=None))

    assert sent["type"] == "response.create"
    assert "tools" not in sent
    assert sent["input"][0]["type"] == "additional_tools"
    assert _lite_tool_types(sent["input"][0]["tools"]) == ["namespace"] * 4
    assert sent["input"][1] == _stale_additional_tools()
