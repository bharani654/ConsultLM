# API App

This folder contains the local FastAPI backend for ConsultLM inference.

Phase 15 adds:

- `GET /health`
- `POST /predict`

The API calls the existing local ConsultLM inference code. It does not add React, Supabase, or deployment code.

Phase 24 adds a deterministic recommendation layer after model inference. The API still returns sentiment, emotion, and topic, and also returns issue category, department, priority, severity, suggested action, summary, escalation level, and estimated resolution time.

Phase 18 adds optional Supabase persistence for prediction results using:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`

If Supabase is not configured, local prediction still works and `stored` is returned as `false`.

Phase 20 adds:

- `GET /history`

The history endpoint reads recent rows from `consultation_analysis` when Supabase is configured. If Supabase is missing, it returns an empty history with `configured: false`.

Phase 21 adds Supabase Auth protection:

- `GET /me`
- `POST /predict` requires `Authorization: Bearer <access_token>`
- `GET /history` requires `Authorization: Bearer <access_token>`

The API validates Supabase email/password sessions with `SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY` by calling Supabase `auth.get_user(access_token)`. `SUPABASE_JWT_SECRET` is not required for normal authentication.

`SUPABASE_URL` must match the frontend `VITE_SUPABASE_URL`. Prediction history is saved with the authenticated Supabase `user_id`, and `/history` only returns rows for that user.

History uses `SUPABASE_SCHEMA` and `SUPABASE_CONSULTATION_ANALYSIS_TABLE`, defaulting to `public.consultation_analysis`.

## Railway Deployment

Railway start command:

```text
python -m apps.api.app.serve
```

The server reads Railway's `PORT` variable and falls back to `API_PORT` for local use.

Required Railway variables:

```text
SUPABASE_URL
SUPABASE_SERVICE_ROLE_KEY
FRONTEND_ORIGINS
```

Set `FRONTEND_ORIGINS` to the Vercel frontend URL so browser requests can pass CORS.
