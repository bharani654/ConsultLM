# ADR: Local-First AI Requirement

## Status

Accepted

## Context

The long-term goal is an independent model that can run offline on a local machine. Consultation comments may contain sensitive information and should not be sent to external AI services.

## Decision

Design the AI layer around local execution and avoid external AI APIs for training, inference, labeling, summarization, or hidden processing.

## Alternatives Considered

- Use cloud AI APIs temporarily: faster to prototype, but conflicts with the learning goal and local-first requirement.
- Depend on hosted model inference: simpler operations, but does not satisfy offline execution.

## Consequences

The project will progress more slowly, but each model component will be understandable and under local control.
