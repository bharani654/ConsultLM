# Database Migrations

This folder is reserved for future ordered PostgreSQL and Supabase migration files.

Phase 21 adds:

- `20260707_add_user_id_to_consultation_analysis.sql`
- `20260708_reload_postgrest_schema_cache.sql`
- `20260710_add_decision_support_to_consultation_analysis.sql`

This migration adds `user_id` to existing `consultation_analysis` tables and creates an index for authenticated user history.

The schema-cache reload file can be run in Supabase SQL editor if the API logs that `consultation_analysis.user_id` does not exist even though the column is visible in Table Editor.

The full current table reference still lives under `database/schemas/consultation_analysis.sql`.

Phase 24 adds deterministic decision-support fields such as `issue_category`,
`responsible_department`, `priority`, `severity`, `suggested_action`,
`ai_summary`, `escalation_level`, and `estimated_resolution_time`.
