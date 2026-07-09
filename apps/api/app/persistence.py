"""Supabase persistence helpers for ConsultLM API predictions."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlparse


LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class PersistenceResult:
    enabled: bool
    saved: bool
    error: str | None = None


@dataclass(frozen=True)
class HistoryResult:
    enabled: bool
    records: list[dict[str, Any]]
    error: str | None = None


def supabase_is_configured() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_SERVICE_ROLE_KEY"))


def create_supabase_client() -> Any:
    from supabase import create_client

    return create_client(
        os.environ["SUPABASE_URL"],
        os.environ["SUPABASE_SERVICE_ROLE_KEY"],
    )


def supabase_schema() -> str:
    return os.getenv("SUPABASE_SCHEMA", "public")


def consultation_analysis_table() -> str:
    return os.getenv("SUPABASE_CONSULTATION_ANALYSIS_TABLE", "consultation_analysis")


def table_query(client: Any) -> Any:
    """Return a Supabase table query with an explicit schema when supported."""
    schema = supabase_schema()
    table_name = consultation_analysis_table()
    schema_method = getattr(client, "schema", None)
    if callable(schema_method):
        return schema_method(schema).table(table_name)
    return client.table(table_name)


def log_supabase_error(action: str, exc: Exception, **context: object) -> None:
    project_host = urlparse(os.getenv("SUPABASE_URL", "")).netloc or "missing_supabase_url"
    LOGGER.warning(
        "Supabase %s failed for project=%s schema=%s table=%s context=%s error=%r",
        action,
        project_host,
        supabase_schema(),
        consultation_analysis_table(),
        context,
        exc,
    )


def save_consultation_analysis(
    *,
    user_id: str,
    comment: str,
    sentiment: str,
    emotion: str,
    topic: str,
    confidence_scores: dict[str, Any] | None,
) -> PersistenceResult:
    """Save prediction output to Supabase when configuration is available."""
    if not supabase_is_configured():
        return PersistenceResult(enabled=False, saved=False)

    try:
        client = create_supabase_client()
    except ImportError:
        LOGGER.warning("Supabase is configured but the supabase package is not installed.")
        return PersistenceResult(enabled=True, saved=False, error="supabase_package_missing")

    try:
        scores = confidence_scores or {}
        payload = {
            "user_id": user_id,
            "comment": comment,
            "sentiment": sentiment,
            "emotion": emotion,
            "topic": topic,
            "sentiment_confidence": scores.get("sentiment"),
            "emotion_confidence": scores.get("emotion"),
            "topic_confidence": scores.get("topic"),
        }
        table_query(client).insert(payload).execute()
        return PersistenceResult(enabled=True, saved=True)
    except Exception as exc:
        log_supabase_error("save", exc, user_id=user_id)
        return PersistenceResult(enabled=True, saved=False, error="supabase_save_failed")


def fetch_consultation_history(*, user_id: str, limit: int = 20) -> HistoryResult:
    """Fetch recent prediction history from Supabase when configured."""
    if not supabase_is_configured():
        return HistoryResult(enabled=False, records=[])

    try:
        client = create_supabase_client()
    except ImportError:
        LOGGER.warning("Supabase is configured but the supabase package is not installed.")
        return HistoryResult(enabled=True, records=[], error="supabase_package_missing")

    try:
        response = (
            table_query(client)
            .select(
                "comment,sentiment,emotion,topic,"
                "sentiment_confidence,emotion_confidence,topic_confidence,created_at"
            )
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        data = getattr(response, "data", None) or []
        return HistoryResult(enabled=True, records=list(data))
    except Exception as exc:
        error_text = str(exc)
        log_supabase_error("history_fetch", exc, user_id=user_id, limit=limit)
        if "user_id" in error_text and "does not exist" in error_text:
            LOGGER.warning(
                "History query could not find user_id. Confirm the API uses the same Supabase "
                "project as the frontend, the table is in schema=%s, and reload the Supabase "
                "PostgREST schema cache if user_id was added recently.",
                supabase_schema(),
            )
        return HistoryResult(enabled=True, records=[], error="supabase_history_fetch_failed")
