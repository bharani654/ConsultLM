# Supabase Infrastructure

This folder is reserved for future Supabase local configuration, policies, and service notes.

Phase 17 designs the first Supabase PostgreSQL table only.

Phase 18 adds optional FastAPI persistence using `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`. It does not add frontend persistence, authentication, row-level security, or deployment configuration.

Phase 21 adds Supabase Auth integration for local development:

- frontend: `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`
- backend auth: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`
- optional JWT fallback: `SUPABASE_JWT_SECRET`
- backend database access: `SUPABASE_SERVICE_ROLE_KEY`

The frontend and backend project URLs must match. The service role key and JWT secret must stay on the backend. The frontend should only use the Supabase anon key.
