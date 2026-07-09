# FastAPI Inference API

Phase 15 adds a local FastAPI backend for ConsultLM inference. Later phases add optional Supabase persistence, prediction history, and Supabase Auth protection.

## CORS

The local API allows browser requests from:

```text
http://127.0.0.1:5173
http://localhost:5173
```

The API accepts the `Authorization` header for authenticated browser requests.

## Application

FastAPI app:

```text
apps/api/app/main.py
```

## Endpoints

### `GET /health`

Returns service health.

Response:

```json
{
  "status": "ok"
}
```

### `POST /predict`

Runs local ConsultLM inference for one consultation comment.

Authentication:

```text
Authorization: Bearer <supabase_access_token>
```

Request:

```json
{
  "comment": "The clinic service is reliable."
}
```

Validation:

- `comment` is required.
- `comment` must not be blank.
- `comment` must be at most 5000 characters.

Response:

```json
{
  "sentiment": "Positive",
  "emotion": "trust",
  "topic": "healthcare",
  "confidence_scores": {
    "sentiment": 0.7,
    "emotion": 0.6,
    "topic": 0.8
  },
  "stored": true
}
```

Actual labels and confidence scores depend on the local checkpoint.

## Supabase Persistence

When Supabase is configured, `POST /predict` stores each prediction in:

```text
public.consultation_analysis
```

Environment variables:

```text
SUPABASE_URL
SUPABASE_SERVICE_ROLE_KEY
SUPABASE_SCHEMA
SUPABASE_CONSULTATION_ANALYSIS_TABLE
```

If either variable is missing, prediction still works and `stored` is `false`.

If Supabase is configured but saving fails, prediction still works and `stored` is `false`.

The default schema and table are:

```text
public.consultation_analysis
```

If history fetch logs `column consultation_analysis.user_id does not exist`, check that:

- backend `SUPABASE_URL` points to the same project you checked in Supabase Table Editor
- `SUPABASE_SCHEMA` is `public` unless the table was created in another schema
- `SUPABASE_CONSULTATION_ANALYSIS_TABLE` is `consultation_analysis`
- Supabase PostgREST schema cache has refreshed after adding `user_id`

Stored fields:

- `user_id`
- `comment`
- `sentiment`
- `emotion`
- `topic`
- `sentiment_confidence`
- `emotion_confidence`
- `topic_confidence`

### `GET /history`

Returns the latest saved predictions from Supabase for the authenticated user.

Authentication:

```text
Authorization: Bearer <supabase_access_token>
```

Query parameters:

| Name | Default | Description |
| --- | ---: | --- |
| `limit` | `20` | Number of records to return. Clamped between `1` and `100`. |

Response:

```json
{
  "configured": true,
  "error": null,
  "records": [
    {
      "comment": "The clinic service is reliable.",
      "sentiment": "Positive",
      "emotion": "trust",
      "topic": "healthcare",
      "confidence_scores": {
        "sentiment": 0.7,
        "emotion": 0.6,
        "topic": 0.8
      },
      "created_at": "2026-07-07T10:00:00Z"
    }
  ]
}
```

If Supabase is not configured, the endpoint returns:

```json
{
  "configured": false,
  "error": null,
  "records": []
}
```

If Supabase history fetch fails, the endpoint returns an empty record list with a safe error code:

```json
{
  "configured": true,
  "error": "supabase_history_fetch_failed",
  "records": []
}
```

### `GET /me`

Returns the authenticated Supabase user identity.

Authentication:

```text
Authorization: Bearer <supabase_access_token>
```

Response:

```json
{
  "id": "00000000-0000-0000-0000-000000000000",
  "email": "user@example.com"
}
```

If Supabase Auth is missing or the token is invalid, protected endpoints return `401` or `503`.

## Local Run Command

From the repository root:

```powershell
$env:PYTHONPATH='ai/src'; uvicorn apps.api.app.main:app --reload
```

For authenticated prediction and history, also set:

```powershell
$env:SUPABASE_URL='https://your-project.supabase.co'
$env:SUPABASE_SERVICE_ROLE_KEY='your-service-role-key'
$env:SUPABASE_SCHEMA='public'
$env:SUPABASE_CONSULTATION_ANALYSIS_TABLE='consultation_analysis'
```

`SUPABASE_URL` must match the frontend `VITE_SUPABASE_URL`.

`SUPABASE_SERVICE_ROLE_KEY` is used by the backend to call Supabase `auth.get_user(access_token)`. This is the primary way the API validates the token sent in the `Authorization` header.

`SUPABASE_JWT_SECRET` is not required for normal authentication. The backend validates browser access tokens through Supabase Auth lookup, not local JWT fallback.

`SUPABASE_SERVICE_ROLE_KEY` is also used to save prediction rows and read history. Keep it only on the backend.

The default inference checkpoint is:

```text
ai/experiments/phase12_training/local-training-run/model_checkpoint.pt
```

## Tests

API tests live in:

```text
apps/api/tests/test_api.py
```

They are skipped automatically when FastAPI is unavailable in the active Python environment.
