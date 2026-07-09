# Railway Infrastructure

Railway deploys the FastAPI backend from the repository root.

The active Railway config lives at:

```text
railway.json
```

Railway is forced to build the backend with:

```text
Dockerfile
```

Python dependencies are listed in:

```text
requirements.txt
```

Railway start command:

```text
python -m apps.api.app.serve
```

The server entrypoint reads Railway's `PORT` environment variable and binds to `0.0.0.0`.

Required Railway variables:

```text
SUPABASE_URL
SUPABASE_SERVICE_ROLE_KEY
FRONTEND_ORIGINS
```

Optional Railway variables:

```text
SUPABASE_SCHEMA=public
SUPABASE_CONSULTATION_ANALYSIS_TABLE=consultation_analysis
API_PORT=8000
```

Set `FRONTEND_ORIGINS` to the deployed Vercel URL, for example:

```text
https://consultlm.vercel.app
```

The prediction endpoint expects the trained checkpoint at:

```text
ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
```
