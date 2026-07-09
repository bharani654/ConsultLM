# Vercel Frontend Deployment

Vercel deploys the React frontend in:

```text
apps/web
```

## Project Settings

Use these Vercel settings:

| Setting | Value |
| --- | --- |
| Framework preset | `Vite` |
| Root directory | `apps/web` |
| Build command | `npm run build` |
| Output directory | `dist` |

If Vercel is configured from the repository root instead, use:

```text
npm run build --workspace @consultlm/web
```

and output:

```text
apps/web/dist
```

## Environment Variables

Required Vercel variables:

```text
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-anon-key
VITE_API_BASE_URL=https://your-railway-service.up.railway.app
```

`VITE_API_BASE_URL` must be the Railway backend base URL without a path.

Do not add `SUPABASE_SERVICE_ROLE_KEY` to Vercel. It belongs only on Railway.

## Supabase Auth Redirects

In Supabase Auth URL configuration, add the Vercel app URL as an allowed site/redirect URL, for example:

```text
https://your-vercel-app.vercel.app
```

## Backend CORS

Set the matching Railway variable:

```text
FRONTEND_ORIGINS=https://your-vercel-app.vercel.app
```
