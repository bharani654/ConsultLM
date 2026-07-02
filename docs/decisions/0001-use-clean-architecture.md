# ADR: Use Clean Architecture

## Status

Accepted

## Context

ConsultLM will combine frontend, backend, database, and local AI concerns. Without clear boundaries, framework details could leak into business rules and make the system difficult to change.

## Decision

Use Clean Architecture as the guiding structure for backend, AI integration, and application workflows.

## Alternatives Considered

- Framework-first structure: faster at the beginning, but more likely to couple business rules to implementation details.
- Single flat project structure: simple for very small projects, but unclear once multiple layers are added.

## Consequences

The project will require more explicit folder boundaries and documentation, but future changes should be easier to isolate and test.
