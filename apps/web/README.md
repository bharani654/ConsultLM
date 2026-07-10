# Web App

This folder contains the React, TypeScript, and Tailwind CSS frontend for local ConsultLM inference.

Phase 16 adds a simple e-consultation analysis UI:

- comment input box
- Analyze button
- loading and error states
- FastAPI `POST /predict` integration
- deterministic decision-support display: issue category, department, priority, severity, action, summary, escalation, and estimated resolution time
- smaller AI analysis details display for sentiment, emotion, topic, and confidence scores

Phase 20 adds recent prediction history:

- calls FastAPI `GET /history`
- displays latest saved predictions and decision-support fields in a responsive table/card layout
- includes loading, empty, unavailable, and error states

Phase 21 adds Supabase Authentication:

- email/password login and signup
- protected analysis workspace
- logged-in user email display
- logout button
- authenticated `POST /predict` and `GET /history` calls with a Supabase access token
- history scoped to the logged-in user

## Local Development

Install dependencies from the repository root:

```powershell
npm install
```

Run the web app:

```powershell
npm run dev --workspace @consultlm/web
```

By default, the frontend calls:

```text
http://127.0.0.1:8000/predict
```

Override the API base URL with:

```powershell
$env:VITE_API_BASE_URL='http://127.0.0.1:8000'
```

Configure Supabase Auth for the frontend with the project URL and anon key:

```powershell
$env:VITE_SUPABASE_URL='https://your-project.supabase.co'
$env:VITE_SUPABASE_ANON_KEY='your-supabase-anon-key'
```

The FastAPI backend must also be running with:

```powershell
$env:SUPABASE_URL='https://your-project.supabase.co'
$env:SUPABASE_SERVICE_ROLE_KEY='your-service-role-key'
```

`VITE_SUPABASE_URL` and backend `SUPABASE_URL` must point to the same Supabase project.

The backend validates the frontend access token with Supabase `auth.get_user(access_token)`. `SUPABASE_JWT_SECRET` is not required for normal authentication.

The frontend does not connect directly to the database. Supabase Auth is used for email/password sessions, and the API stores and reads prediction rows for the authenticated user.

## Vercel Deployment

Use Vercel with:

```text
Root directory: apps/web
Framework preset: Vite
Build command: npm run build
Output directory: dist
```

Required Vercel variables:

```text
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
VITE_API_BASE_URL=https://your-railway-service.up.railway.app
```

`VITE_API_BASE_URL` is read by the React app at build time and should point to the Railway FastAPI backend.
