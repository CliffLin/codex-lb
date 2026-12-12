## Why

A Codex client that is not in Responses-Lite mode sends its tool catalog in
the top-level `tools` list, including `namespace` and hosted tools. This
happens, for example, when a client switches models. When such a client
resumes a session that an earlier Lite
model recorded, its history replays an `additional_tools` item, the proxy
classifies the request as Lite, and the upstream rejects every turn with
"X-OpenAI-Internal-Codex-Responses-Lite only supports function tools, custom
tools, and client-executed tool search."

## What Changes

- In the shared Lite finalizer, omit unsupported hosted declarations in
  both top-level and replayed catalogs. When top-level `tools` contains an
  active namespace, re-declare client tools the way Codex's Lite serializer
  (`create_tools_json_for_responses_lite`) does: a leading `additional_tools`
  input item where function and custom tools join the default `functions`
  namespace and other client declarations are kept unchanged.
- Fully deferred namespaces (Codex guardian replay) stay at the top level.
- Requests whose tools Lite already accepts, and all non-Lite
  requests, are unchanged.

## Capabilities

### Modified Capabilities

- `responses-api-compat`: Lite tool-declaration normalization.

## Impact

One shared egress finalizer and regression tests. No flag, migration or
response rewriting: tool names and namespaces round-trip unchanged.
