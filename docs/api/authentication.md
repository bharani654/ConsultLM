# Authentication

Phase 21 uses Supabase Auth with email and password.

## Frontend

The React app uses:

- `VITE_SUPABASE_URL`
- `VITE_SUPABASE_ANON_KEY`

Users can log in, sign up, and log out from the web app. The analysis workspace is protected and only renders after a Supabase session is available.

## Backend

Protected FastAPI endpoints require:

```text
Authorization: Bearer <supabase_access_token>
```

The API validates the access token with:

- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`

`SUPABASE_URL` must be the same project URL used by `VITE_SUPABASE_URL`.

The backend first calls Supabase Auth with `auth.get_user(access_token)`. This is the main supported method for tokens sent from the React app.

`SUPABASE_JWT_SECRET` is not required for normal authentication. The backend does not depend on local JWT fallback for browser access tokens.

Protected endpoints:

- `GET /me`
- `POST /predict`
- `GET /history`

Prediction rows are saved with the authenticated `user_id`, and history queries are filtered by that same `user_id`.

The service role key is also used for database persistence. It must stay on the backend only. Do not put it in the React app.

## Future Hardening

Row-level security policy design is still a future database hardening step. The current local API uses the service role key on the backend only and does not expose it to the frontend.
