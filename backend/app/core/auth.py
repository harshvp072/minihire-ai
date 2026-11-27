"""
JWT authentication dependency for FastAPI.

Supabase issues JWTs signed with the project's JWT secret (HS256).
Every protected endpoint uses `Depends(get_current_user)` to verify the
token and return the authenticated user's Supabase UUID.

The JWT secret lives in SUPABASE_JWT_SECRET in .env.
Get it from: Supabase Dashboard -> Project Settings -> API -> JWT Settings -> JWT Secret
"""
import logging
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_bearer = HTTPBearer(auto_error=True)


@dataclass
class AuthUser:
    """Minimal user info extracted from a verified Supabase JWT."""
    id: str        # Supabase user UUID (sub claim)
    email: str | None


def _decode_token(token: str) -> dict:
    """
    Verify and decode a Supabase JWT.
    Raises HTTPException 401 on any failure.
    """
    if not settings.supabase_jwt_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured on this server. Set SUPABASE_JWT_SECRET.",
        )
    try:
        payload = jwt.decode(
            token,
            settings.supabase_jwt_secret,
            algorithms=["HS256"],
            options={"verify_aud": False},  # Supabase JWTs use "authenticated" audience
        )
        return payload
    except JWTError as exc:
        logger.warning("JWT verification failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)],
) -> AuthUser:
    """
    FastAPI dependency — extracts and verifies the Bearer JWT from the
    Authorization header. Returns the authenticated user's Supabase UUID.

    Usage:
        @router.get("/protected")
        def protected(user: Annotated[AuthUser, Depends(get_current_user)]):
            ...
    """
    payload = _decode_token(credentials.credentials)
    user_id: str | None = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token is missing user identity.",
        )
    return AuthUser(id=user_id, email=payload.get("email"))


# Type alias for convenience in route signatures
CurrentUser = Annotated[AuthUser, Depends(get_current_user)]
