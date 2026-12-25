# Validated, idempotent event ingestion

## Business problem

Event-driven applications may receive repeated deliveries from an upstream service. A consumer should reject malformed events, avoid duplicate writes and identify conflicting uses of an event identifier.

## Implementation

```mermaid
flowchart LR
    A[Incoming event] --> B[Validate and canonicalize]
    B --> C[SQLite transaction]
    C --> D{Event ID exists?}
    D -->|No| E[Store event]
    D -->|Yes, identical| F[Duplicate: no write]
    D -->|Yes, different| G[Reject conflict]
```

The module accepts a small event contract with event ID, customer ID, event type and timestamp. SQLite enforces event ID uniqueness. Canonical JSON permits a deterministic comparison of previously stored and newly submitted content.

## Run tests

From this directory, with Python 3:

```sh
python -m unittest -v
```

The tests cover successful insertion, duplicate delivery, conflicting event payloads and invalid inputs.

## Scope

This is a local demonstration, not a deployed API. It uses synthetic identifiers and requires no credentials or external packages. A production service would need transport authentication, authorization, concurrency review, secure storage, monitoring and a defined replay and retention policy.
