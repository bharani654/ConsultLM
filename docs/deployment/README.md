# Deployment Documentation

ConsultLM deployment targets:

- Frontend: Vercel.
- Backend FastAPI: Railway.
- Auth and database: Supabase.

Deployment docs:

- [Railway Backend](railway-plan.md)
- [Vercel Frontend](vercel-frontend.md)
- [Environment Variables](environment-variables.md)
- [Release Checklist](release-checklist.md)

The backend Railway config is:

```text
railway.json
```

The backend Docker build is:

```text
Dockerfile
```

The backend start command is:

```text
python -m apps.api.app.serve
```
