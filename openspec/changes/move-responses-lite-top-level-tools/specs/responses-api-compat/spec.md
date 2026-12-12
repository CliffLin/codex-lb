## ADDED Requirements

### Requirement: Responses Lite egress moves rejected top-level tools into additional_tools

When a final upstream payload is advertised as Responses-Lite and its top-level `tools` list contains an active namespace, the proxy MUST move the active client catalog into a leading `additional_tools` input item with role `developer`. Fully deferred namespaces MUST stay in top-level `tools`. The proxy MUST omit unsupported hosted declarations from top-level and replayed catalogs without discarding other replayed tools or changing call history.

#### Scenario: Non-Lite client resumes Lite history

- **GIVEN** a request whose input replays an `additional_tools` item
- **WHEN** its top-level `tools` include an active `namespace`
- **THEN** the upstream payload declares it in a leading `additional_tools` item followed by the replayed input

#### Scenario: Hosted tools in a replay

- **WHEN** a Lite request includes `web_search` and client-executed `tool_search` in a replayed catalog
- **THEN** the proxy drops `web_search` but preserves the catalog and its client-executed search

#### Scenario: Guardian replay

- **WHEN** a Lite request declares a namespace whose members are all `defer_loading: true`
- **THEN** that namespace stays in top-level `tools`

#### Scenario: Accepted or non-Lite tools

- **WHEN** a Lite request's declarations are all accepted, or a request is not advertised as Lite
- **THEN** its tools and input are unchanged

### Requirement: Moved Lite tool declarations keep Codex names

Moved function and custom tools MUST become members of a namespace named `functions` placed at the position of the first one, merged with the members of a moved `functions` namespace. Every other moved declaration MUST be kept unchanged, so tool names and namespaces round-trip without response rewriting.

#### Scenario: Mixed catalog

- **WHEN** top-level tools are `exec_command`, namespace `clock`, and `web_search`
- **THEN** the leading `additional_tools` item declares namespace `functions` with `exec_command`, then `clock`, without `web_search`
