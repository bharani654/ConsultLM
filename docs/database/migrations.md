# Migrations

Future database changes should be captured in ordered migration files.

Migration rules:

- Use clear names that describe the change.
- Keep migrations focused.
- Avoid editing already-applied migrations.
- Document any data migration risks.

Phase 21 adds an ordered migration:

```text
database/migrations/20260707_add_user_id_to_consultation_analysis.sql
```

It adds `user_id` for Supabase Auth ownership and creates a `user_id, created_at desc` index for per-user history queries. Existing legacy rows should be backfilled or removed before enforcing `user_id not null` on an already populated table.

Phase 22 history troubleshooting adds:

```text
database/migrations/20260708_reload_postgrest_schema_cache.sql
```

Run it in Supabase SQL editor if PostgREST still reports `consultation_analysis.user_id` as missing after the column was added.
