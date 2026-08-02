"""
Companion module router.
"""

from fastapi import APIRouter, Depends, Request
from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.core.exceptions import NotFoundException
from app.modules.companion.schemas import ChatRequest
from app.modules.companion import service

router = APIRouter(prefix="/companion", tags=["Companion"])


@router.post("/chat", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def chat(request: Request, body: ChatRequest):
    user_id = request.state.user["sub"]
    result = await service.send_message(
        user_id=user_id,
        message=body.message,
        session_id=body.session_id,
    )
    return success_response(data=result)


@router.get("/sessions", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def list_sessions(request: Request):
    user_id = request.state.user["sub"]
    result = await service.list_sessions(user_id)
    return success_response(data=result)


@router.get("/sessions/{session_id}", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def get_session(request: Request, session_id: str):
    user_id = request.state.user["sub"]
    result = await service.get_session_detail(user_id, session_id)
    if not result:
        raise NotFoundException("Session not found")
    return success_response(data=result)
