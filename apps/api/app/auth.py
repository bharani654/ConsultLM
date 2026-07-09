"""Supabase Auth helpers for protected ConsultLM API routes."""

from __future__ import annotations

import os
from dataclasses import dataclass

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class AuthenticatedUser:
    id: str
    email: str | None = None


def _supabase_auth_lookup_is_configured() -> bool:
    return bool(os.getenv("SUPABASE_URL") and os.getenv("SUPABASE_SERVICE_ROLE_KEY"))


def supabase_auth_is_configured() -> bool:
    return _supabase_auth_lookup_is_configured()


def _get_user_from_supabase_auth(token: str) -> AuthenticatedUser:
    if not os.getenv("SUPABASE_URL") or not os.getenv("SUPABASE_SERVICE_ROLE_KEY"):
        raise HTTPException(status_code=503, detail="Supabase Auth lookup is not configured")

    try:
        from supabase import create_client
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="Supabase package is not installed") from exc

    try:
        client = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
        response = client.auth.get_user(token)
        user = response.user
        if user is None:
            raise HTTPException(status_code=401, detail="Invalid authentication token")
        return AuthenticatedUser(id=str(user.id), email=getattr(user, "email", None))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid authentication token") from exc


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> AuthenticatedUser:
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Authentication required")
    if credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authorization header must use Bearer token")
    if not supabase_auth_is_configured():
        print("Authentication verification path: supabase_auth_get_user_not_configured")
        raise HTTPException(status_code=503, detail="Supabase Auth lookup is not configured")

    token = credentials.credentials.strip()
    print("Authentication verification path: supabase_auth_get_user")
    try:
        return _get_user_from_supabase_auth(token)
    except HTTPException as exc:
        print("Authentication verification path: supabase_auth_get_user_failed")
        if exc.status_code == 503:
            raise
        raise HTTPException(
            status_code=401,
            detail=f"Invalid authentication token. Supabase Auth lookup failed: {exc.detail}",
        ) from exc
