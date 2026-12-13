## ADDED Requirements

### Requirement: Mixed weekly-only capacity in pooled Responses quota

Pooled Responses headers SHALL omit an exhausted five-hour window only when an upstream response identifies a serving account with remaining weekly-only quota. Unknown routes and five-hour owners MUST retain the original headers. Native WebSocket events MUST preserve the serving account's own windows. Unkeyed usage reflects pooled capacity. Account history and key limits MUST remain unchanged.

#### Scenario: Bound continuation

- **GIVEN** a previous response binds a turn to a saturated account
- **WHEN** another account has weekly capacity
- **THEN** the original primary and reset remain visible

#### Scenario: Weekly-only account remains usable

- **GIVEN** all five-hour rows are saturated and another eligible account reports only a weekly primary with remaining quota
- **WHEN** the weekly-only account serves the request or the client reads unkeyed pooled usage
- **THEN** the weekly summary remains and the five-hour window is absent

#### Scenario: Weekly-only account exhausted

- **GIVEN** both cohorts are exhausted
- **WHEN** a client reads pooled quota
- **THEN** the five-hour exhaustion and reset remain visible
