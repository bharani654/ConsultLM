# Railway Plan

Railway deploys the ConsultLM FastAPI backend.

## Configuration

Railway config:

```text
railway.json
```

Railway build file:

```text
Dockerfile
```

Python dependencies:

```text
requirements.txt
```

Start command:

```text
python -m apps.api.app.serve
```

The start module reads Railway's `PORT` variable and serves:

```text
apps.api.app.main:app
```

The Dockerfile uses `python:3.10-slim`, sets `WORKDIR /app`, installs `requirements.txt`, copies the full repository, sets `PYTHONPATH=ai/src`, exposes port `8000`, and starts the FastAPI backend with the command above.

## Environment Variables

Required:

```text
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
FRONTEND_ORIGINS=https://your-vercel-app.vercel.app
```

For multiple allowed frontends, use comma-separated origins. `FRONTEND_ORIGINS=*` is accepted for temporary troubleshooting, but explicit Vercel origins are safer for production.

Optional:

```text
SUPABASE_SCHEMA=public
SUPABASE_CONSULTATION_ANALYSIS_TABLE=consultation_analysis
API_PORT=8000
```

`SUPABASE_SERVICE_ROLE_KEY` must stay on Railway only. Do not expose it to Vercel or browser code.

## Health Check

Railway checks:

```text
GET /health
```

## Model Artifact

The prediction endpoint loads the existing local checkpoint path:

```text
ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
```

Make sure the deployed Railway service has access to that artifact before using `POST /predict`. This deployment preparation does not change AI model logic.

## Frontend Connection

After Railway assigns the backend URL, set Vercel:

```text
VITE_API_BASE_URL=https://your-railway-service.up.railway.app
```

The backend CORS allow-list is controlled by `FRONTEND_ORIGINS`.
