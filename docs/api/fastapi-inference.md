# FastAPI Inference API

Phase 15 adds a local FastAPI backend for ConsultLM inference only.

It does not add React, Supabase, or deployment code.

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
  }
}
```

Actual labels and confidence scores depend on the local checkpoint.

## Local Run Command

From the repository root:

```powershell
$env:PYTHONPATH='ai/src'; uvicorn apps.api.app.main:app --reload
```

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
