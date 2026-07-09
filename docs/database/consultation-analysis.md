# Consultation Analysis Table

Phase 17 designs the Supabase PostgreSQL table for storing ConsultLM analysis results.

This phase is schema and documentation only. It does not connect the frontend, add authentication, change AI model logic, or apply deployment configuration.

## Schema File

Reference schema:

```text
database/schemas/consultation_analysis.sql
```

## Table

```text
public.consultation_analysis
```

## Purpose

Stores one local analysis result for one consultation comment.

The table is intended to capture the comment text, predicted labels, confidence scores, and creation timestamp after future API or backend persistence is added.

## Columns

| Column | Type | Required | Description |
| --- | --- | --- | --- |
| `id` | `uuid` | Yes | Primary key generated with `gen_random_uuid()`. |
| `user_id` | `uuid` | Yes | Supabase Auth user that owns the analysis row. |
| `comment` | `text` | Yes | Consultation comment that was analyzed. Must not be blank. |
| `sentiment` | `text` | Yes | Predicted sentiment label. |
| `emotion` | `text` | Yes | Predicted emotion label. |
| `topic` | `text` | Yes | Predicted topic label. |
| `sentiment_confidence` | `numeric(5,4)` | No | Confidence score from `0.0000` to `1.0000`. |
| `emotion_confidence` | `numeric(5,4)` | No | Confidence score from `0.0000` to `1.0000`. |
| `topic_confidence` | `numeric(5,4)` | No | Confidence score from `0.0000` to `1.0000`. |
| `created_at` | `timestamptz` | Yes | Timestamp when the row is inserted. Defaults to `now()`. |

## Constraints

The schema includes checks for:

- non-blank comments
- allowed sentiment labels
- allowed emotion labels
- allowed topic labels
- confidence values between `0` and `1`

## Indexes

Planned indexes:

- `created_at desc` for recent analysis history
- `user_id, created_at desc` for authenticated user history
- `sentiment` for filtering by sentiment
- `topic` for filtering by consultation area

## Out of Scope

Not included in Phase 17:

- frontend persistence
- authentication
- row-level security policies
- deployment configuration
- AI model changes

Phase 18 adds optional FastAPI persistence into this table when Supabase environment variables are configured.

Phase 20 adds a FastAPI history endpoint and frontend history display that read recent rows from this table.

Phase 21 adds Supabase Authentication. New rows are saved with `user_id`, and the API returns history only for the authenticated user. Row-level security policy design remains a future database hardening step.
