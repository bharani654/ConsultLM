# System Overview

ConsultLM is planned as a modular monorepo for an offline consultation sentiment analysis system.

The system will eventually include:

- A React frontend for user workflows.
- A FastAPI backend for application use cases.
- A PostgreSQL database managed through Supabase.
- A local Python and PyTorch AI layer for offline model development and inference.
- A deterministic recommendation layer that turns sentiment, emotion, topic, confidence, and comment text into decision-support fields for administrators.
- Documentation and infrastructure planning that keep the system understandable.

Phase 2 only creates the repository scaffold and documentation boundaries.

Phase 24 adds the decision-support flow:

```text
Citizen comment
-> tokenizer
-> ConsultLM transformer
-> sentiment, emotion, topic
-> deterministic recommendation engine
-> issue category, department, priority, severity, suggested action, summary, escalation, resolution time
-> Supabase history
-> React result and history display
```

The recommendation engine is separate from React, FastAPI route handlers, Supabase persistence, and model code so its rules can be explained and tested independently.
