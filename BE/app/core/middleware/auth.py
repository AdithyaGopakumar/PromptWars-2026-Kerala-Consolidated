"""
Authentication dependencies.

Use these as FastAPI dependencies on routes or routers that need auth.
Routes without these dependencies are public.
"""

import logging
from fastapi import Request
from app.core.exceptions import UnauthorizedException, ForbiddenException
from app.modules.auth.service import decode_access_token

logger = logging.getLogger(__name__)


async def require_auth(request: Request) -> dict:
    """
    Dependency: ensures the request carries a valid JWT Bearer token.
    Populates `request.state.user` with decoded token payload.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        raise UnauthorizedException("Missing Authorization header")

    parts = auth_header.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise UnauthorizedException("Invalid Authorization header format. Expected 'Bearer <token>'")

    token = parts[1]
    payload = decode_access_token(token)
    if not payload:
        raise UnauthorizedException("Invalid or expired token")

    request.state.user = payload
    return payload


async def require_admin(request: Request) -> dict:
    """
    Dependency: ensures the request is from an admin user or caregiver.
    """
    user = await require_auth(request)
    if user.get("role") not in ("admin", "caregiver"):
        raise ForbiddenException("Admin or caregiver access required")
    return user
