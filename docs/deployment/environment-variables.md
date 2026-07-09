# Environment Variables

ConsultLM uses separate environment variables for Railway, Vercel, and Supabase.

## Railway Backend

Required:

```text
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
FRONTEND_ORIGINS=https://your-vercel-app.vercel.app
```

Use a comma-separated list for multiple frontend domains:

```text
FRONTEND_ORIGINS=https://your-vercel-app.vercel.app,https://www.your-domain.com
```

For a temporary open CORS deployment, `FRONTEND_ORIGINS=*` is accepted. Prefer explicit origins for production.

Optional:

```text
PORT=8000
API_PORT=8000
SUPABASE_SCHEMA=public
SUPABASE_CONSULTATION_ANALYSIS_TABLE=consultation_analysis
```

Railway normally sets `PORT` automatically. The backend start command uses `PORT` first and falls back to `API_PORT`.

## Vercel Frontend

Required:

```text
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
VITE_API_BASE_URL=https://your-railway-service.up.railway.app
```

Only `VITE_` variables are exposed to the browser. Never put `SUPABASE_SERVICE_ROLE_KEY` in Vercel.

## Supabase

Use the same Supabase project for:

- Vercel `VITE_SUPABASE_URL`
- Railway `SUPABASE_URL`

The frontend uses the anon key for Auth. The backend uses the service role key to validate access tokens with `auth.get_user(access_token)` and to read/write prediction history.
