"""FastAPI backend for local ConsultLM inference."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator


app = FastAPI(
    title="ConsultLM API",
    version="0.1.0",
    description="Local FastAPI backend for ConsultLM inference.",
)


class HealthResponse(BaseModel):
    status: str


class PredictRequest(BaseModel):
    comment: str = Field(..., min_length=1, max_length=5000)

    @field_validator("comment")
    @classmethod
    def comment_must_not_be_blank(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("comment must not be blank")
        return normalized


class ConfidenceScores(BaseModel):
    sentiment: float | None = None
    emotion: float | None = None
    topic: float | None = None


class PredictResponse(BaseModel):
    sentiment: str
    emotion: str
    topic: str
    confidence_scores: ConfidenceScores | None = None


def run_local_prediction(comment: str) -> dict[str, Any]:
    """Run local ConsultLM inference."""
    from consultlm_ai.inference import predict

    checkpoint_path = Path("ai/experiments/phase12_training/local-training-run/model_checkpoint.pt")
    return predict(comment=comment, checkpoint_path=checkpoint_path)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post("/predict", response_model=PredictResponse)
def predict_comment(request: PredictRequest) -> PredictResponse:
    try:
        prediction = run_local_prediction(request.comment)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Prediction failed") from exc

    confidence_scores = prediction.get("confidence_scores")
    return PredictResponse(
        sentiment=str(prediction["sentiment"]),
        emotion=str(prediction["emotion"]),
        topic=str(prediction["topic"]),
        confidence_scores=ConfidenceScores(**confidence_scores) if confidence_scores else None,
    )

