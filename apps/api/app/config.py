"""Runtime configuration helpers for the ConsultLM API."""

from __future__ import annotations


DEFAULT_CORS_ORIGINS = (
    "http://127.0.0.1:5173",
    "http://localhost:5173",
)


def parse_cors_origins(value: str | None) -> list[str]:
    if not value:
        return list(DEFAULT_CORS_ORIGINS)

    configured_origins = [origin.strip().rstrip("/") for origin in value.split(",")]
    if "*" in configured_origins:
        return ["*"]

    origins: list[str] = []
    for origin in configured_origins:
        if origin and origin not in origins:
            origins.append(origin)
    return origins or list(DEFAULT_CORS_ORIGINS)
