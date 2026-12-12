## Context and decisions

Codex names a call by `namespace` + `name`, and resolves a call without a
namespace to the default `functions` namespace
(`ToolName::with_default_namespace`). In Lite mode Codex sends no top-level
tools; it declares the catalog in a leading `additional_tools` item, merging
function and custom tools into the `functions` namespace and keeping other
namespaces and client-side tool search as they are. This follows
`codex-rs/core/src/client.rs` and `codex-rs/tools/src/tool_spec.rs`.
Codex's `responses_lite_omits_hosted_tools_without_standalone_extensions`
test excludes hosted web search and image generation. The proxy cannot
substitute a client extension that was never registered.

Flattening non-default namespaces into plain functions was rejected: the model
would call them without their namespace and Codex would route those calls to
`functions.<name>`, which does not exist. Dropping them would hide tools the
client can still execute. Moving the catalog into `additional_tools` keeps
every name and namespace, so calls need no mapping back.

Example: top-level `[exec_command, clock{now}, web_search]` on a Lite request
becomes input item `additional_tools[functions{exec_command}, clock{now}]`
before the replayed history, and `tools` is removed.

## Boundaries and risks

Only Lite catalogs are normalized. Historical namespaces can contain the
only definition of a tool, so keep them and all call/output items intact.
Filter hosted declarations by replacing affected catalog items rather than
mutating shared history. The transform is idempotent.
