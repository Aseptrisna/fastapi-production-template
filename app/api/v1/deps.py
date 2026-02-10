import jwt
from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.common.exceptions import ForbiddenException, UnauthorizedException
from app.core.config import settings
from app.core.db import get_db
from app.core.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict:
    """Decode JWT and return payload dict with at least 'sub' and 'role'."""
    if credentials is None:
        raise UnauthorizedException(message="Not authenticated")

    try:
        payload = decode_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(message="Token has expired")
    except jwt.PyJWTError:
        raise UnauthorizedException(message="Invalid token")

    if payload.get("type") != "access":
        raise UnauthorizedException(message="Invalid token type")

    return payload


def require_role(*allowed_roles: str):
    """Dependency factory — restrict endpoint to specific roles.

    Usage:
        @router.get("/admin", dependencies=[Depends(require_role("admin"))])
    """

    async def _check(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") not in allowed_roles:
            raise ForbiddenException(message="Insufficient permissions")
        return current_user

    return _check


# Re-export for convenience
__all__ = ["get_db", "get_current_user", "require_role"]
