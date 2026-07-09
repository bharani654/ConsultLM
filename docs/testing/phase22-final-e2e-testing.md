# Phase 22 Final End-to-End Testing

Phase 22 validates the authenticated ConsultLM flow without changing AI model logic.

## Local Automated Checks

Run from the repository root:

```powershell
npm run build --workspace @consultlm/web
```

```powershell
& 'C:\Users\Bharanika_Sree\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m py_compile apps/api/app/main.py apps/api/app/persistence.py apps/api/app/auth.py apps/api/tests/test_api.py apps/api/tests/test_persistence.py
```

```powershell
$env:PYTHONPATH='ai/src'; & 'C:\Users\Bharanika_Sree\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe' -m unittest discover -s apps/api/tests -p 'test_*.py'
```

Current local result:

- frontend production build passes
- API syntax checks pass
- persistence unit tests verify `user_id` is inserted and used for history filtering
- FastAPI endpoint tests are skipped in the bundled runtime when FastAPI is not installed

## Browser Smoke Test Without Supabase Credentials

The local browser smoke test verifies:

- unauthenticated users see the secure Login/Signup screen
- the main analysis workspace is protected while no session exists
- Signup mode renders email and password fields
- Login mode renders email and password fields
- missing Supabase frontend config shows a clear error
- switching between Login and Signup clears stale auth messages

Live signup/login cannot be completed unless `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` are configured.

## Required Environment

Frontend:

```powershell
$env:VITE_API_BASE_URL='http://127.0.0.1:8000'
$env:VITE_SUPABASE_URL='https://your-project.supabase.co'
$env:VITE_SUPABASE_ANON_KEY='your-supabase-anon-key'
```

Backend:

```powershell
$env:PYTHONPATH='ai/src'
$env:SUPABASE_URL='https://your-project.supabase.co'
$env:SUPABASE_SERVICE_ROLE_KEY='your-service-role-key'
```

The frontend `VITE_SUPABASE_URL` and backend `SUPABASE_URL` must be the same project URL.

The backend validates browser access tokens with Supabase `auth.get_user(access_token)`. `SUPABASE_JWT_SECRET` is not required for normal authentication.

Start FastAPI:

```powershell
uvicorn apps.api.app.main:app --reload
```

Start React:

```powershell
npm run dev --workspace @consultlm/web
```

## Manual Credentialed E2E Checklist

1. Open `http://localhost:5173`.
2. Verify the protected route shows the Login screen before authentication.
3. Switch to Signup and create a test user with email/password.
4. If email confirmation is enabled, confirm the user in Supabase Auth.
5. Log in with the same test user.
6. Verify the analysis page appears and shows the logged-in user email.
7. Submit a consultation comment.
8. Verify `POST /predict` returns sentiment, emotion, topic, confidence scores, and `stored: true`.
9. In Supabase Table Editor, open `consultation_analysis`.
10. Verify the inserted row includes the authenticated user's `user_id`.
11. Open the app history section and verify the new row appears.
12. Create or log in as a second user.
13. Verify `/history` only returns records for the second user's `user_id`.
14. Log out.
15. Verify the app returns to the Login screen and the analysis workspace is no longer visible.

## Expected API Behavior

Protected endpoints require:

```text
Authorization: Bearer <supabase_access_token>
```

Expected protected endpoints:

- `GET /me`
- `POST /predict`
- `GET /history`

Expected database behavior:

- `/predict` saves `comment`, labels, confidence scores, and `user_id`
- `/history` filters rows by the authenticated `user_id`
- rows from other users are not returned by the API

## Bugs Fixed In Phase 22

- Auth mode switching now clears stale success/error messages when moving between Login and Signup.
