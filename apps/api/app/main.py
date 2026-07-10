"""FastAPI backend for local ConsultLM inference."""

from __future__ import annotations

import logging
import os
import traceback
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from apps.api.app.auth import AuthenticatedUser, get_current_user
from apps.api.app.config import parse_cors_origins
from apps.api.app.persistence import fetch_consultation_history, save_consultation_analysis
from apps.api.app.recommendation import generate_recommendation


LOGGER = logging.getLogger(__name__)


def print_exception_details(exc: Exception) -> None:
    print(f"Prediction exception type: {type(exc).__name__}", flush=True)
    print(f"Prediction exception message: {exc}", flush=True)
    print("Prediction exception traceback:", flush=True)
    print("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)), flush=True)


app = FastAPI(
    title="ConsultLM API",
    version="0.1.0",
    description="Local FastAPI backend for ConsultLM inference.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=parse_cors_origins(os.getenv("FRONTEND_ORIGINS")),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class HealthResponse(BaseModel):
    status: str


class UserResponse(BaseModel):
    id: str
    email: str | None = None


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
    issue_category: str
    responsible_department: str
    priority: str
    severity: str
    suggested_action: str
    ai_summary: str
    escalation_level: str
    estimated_resolution_time: str
    stored: bool = False


class HistoryRecord(BaseModel):
    comment: str
    sentiment: str
    emotion: str
    topic: str
    confidence_scores: ConfidenceScores
    issue_category: str
    responsible_department: str
    priority: str
    severity: str
    suggested_action: str
    ai_summary: str
    escalation_level: str
    estimated_resolution_time: str
    created_at: str


class HistoryResponse(BaseModel):
    records: list[HistoryRecord]
    configured: bool
    error: str | None = None


def run_local_prediction(comment: str) -> dict[str, Any]:
    """Run local ConsultLM inference."""
    from consultlm_ai.inference import predict

    checkpoint_path = Path("ai/experiments/phase12_training/local-training-run/model_checkpoint.pt")
    return predict(comment=comment, checkpoint_path=checkpoint_path)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/me", response_model=UserResponse)
def me(current_user: AuthenticatedUser = Depends(get_current_user)) -> UserResponse:
    return UserResponse(id=current_user.id, email=current_user.email)


@app.get("/history", response_model=HistoryResponse)
def prediction_history(
    response: Response,
    limit: int = 20,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> HistoryResponse:
    safe_limit = max(1, min(limit, 100))
    response.headers["Cache-Control"] = "no-store"
    print(f"History verification path: GET /history user_id={current_user.id} limit={safe_limit}")
    history = fetch_consultation_history(user_id=current_user.id, limit=safe_limit)
    records = [
        HistoryRecord(
            comment=str(row["comment"]),
            sentiment=str(row["sentiment"]),
            emotion=str(row["emotion"]),
            topic=str(row["topic"]),
            confidence_scores=ConfidenceScores(
                sentiment=row.get("sentiment_confidence"),
                emotion=row.get("emotion_confidence"),
                topic=row.get("topic_confidence"),
            ),
            issue_category=str(row.get("issue_category") or "Not available"),
            responsible_department=str(row.get("responsible_department") or "Not available"),
            priority=str(row.get("priority") or "Not available"),
            severity=str(row.get("severity") or "Not available"),
            suggested_action=str(row.get("suggested_action") or "Not available"),
            ai_summary=str(row.get("ai_summary") or "Not available"),
            escalation_level=str(row.get("escalation_level") or "Not available"),
            estimated_resolution_time=str(row.get("estimated_resolution_time") or "Not available"),
            created_at=str(row["created_at"]),
        )
        for row in history.records
    ]
    return HistoryResponse(records=records, configured=history.enabled, error=history.error)


@app.post("/predict", response_model=PredictResponse)
def predict_comment(
    request: PredictRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
) -> PredictResponse:
    try:
        prediction = run_local_prediction(request.comment)
    except FileNotFoundError as exc:
        print_exception_details(exc)
        LOGGER.exception("Prediction checkpoint is unavailable: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        LOGGER.exception("Prediction failed with unexpected error: %s", exc)
        raise HTTPException(status_code=500, detail="Prediction failed") from exc

    confidence_scores = prediction.get("confidence_scores")
    recommendation = generate_recommendation(
        comment=request.comment,
        sentiment=str(prediction["sentiment"]),
        emotion=str(prediction["emotion"]),
        topic=str(prediction["topic"]),
        confidence_scores=confidence_scores if isinstance(confidence_scores, dict) else None,
    )
    persistence_result = save_consultation_analysis(
        user_id=current_user.id,
        comment=request.comment,
        sentiment=str(prediction["sentiment"]),
        emotion=str(prediction["emotion"]),
        topic=str(prediction["topic"]),
        confidence_scores=confidence_scores if isinstance(confidence_scores, dict) else None,
        recommendation=recommendation.to_dict(),
    )
    return PredictResponse(
        sentiment=str(prediction["sentiment"]),
        emotion=str(prediction["emotion"]),
        topic=str(prediction["topic"]),
        confidence_scores=ConfidenceScores(**confidence_scores) if confidence_scores else None,
        **recommendation.to_dict(),
        stored=persistence_result.saved,
    )
