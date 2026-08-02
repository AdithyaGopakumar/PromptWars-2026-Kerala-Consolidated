"""
Safety Planning module router.
"""

from fastapi import APIRouter, Depends, Request
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.modules.safety.schemas import SafetyPlanRequest
from app.modules.safety import service

router = APIRouter(prefix="/safety", tags=["Safety"])


@router.post("/plan", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def create_or_update_plan(request: Request, body: SafetyPlanRequest):
    user_id = request.state.user["sub"]
    result = await service.create_or_update_plan(user_id, body.model_dump())
    return success_response(data=result, status_code=status.HTTP_200_OK)


@router.get("/plan", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def get_plan(request: Request):
    user_id = request.state.user["sub"]
    result = await service.get_plan(user_id)
    if not result:
        return success_response(data={"plan": None})
    return success_response(data=result)
