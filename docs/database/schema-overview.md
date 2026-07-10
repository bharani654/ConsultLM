# Schema Overview

The future schema should support consultation comments, labels, prediction history, dataset records, users, and model evaluation metadata.

Schema design should be documented before migrations are created.

## Phase 17 Table

Phase 17 introduces a schema design for:

```text
public.consultation_analysis
```

The table stores local ConsultLM analysis results:

- `id`
- `user_id`
- `comment`
- `sentiment`
- `emotion`
- `topic`
- `sentiment_confidence`
- `emotion_confidence`
- `topic_confidence`
- `issue_category`
- `responsible_department`
- `priority`
- `severity`
- `suggested_action`
- `ai_summary`
- `escalation_level`
- `estimated_resolution_time`
- `created_at`

See [Consultation Analysis Table](consultation-analysis.md) for the detailed design.
