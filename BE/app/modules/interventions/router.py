"""
Interventions module router.
"""

from fastapi import APIRouter, Depends, Request
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.modules.interventions.schemas import CheckInRequest
from app.modules.interventions import service

router = APIRouter(prefix="/interventions", tags=["Interventions"])


@router.post("/check-in", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def check_in(request: Request, body: CheckInRequest):
    user_id = request.state.user["sub"]
    result = await service.submit_check_in(
        user_id=user_id,
        mood_score=body.mood_score,
        energy_level=body.energy_level,
        craving_level=body.craving_level,
        triggers=body.triggers_encountered,
        coping_used=body.coping_mechanisms_used,
        notes=body.notes,
    )
    return success_response(data=result, status_code=status.HTTP_201_CREATED)


@router.get("/mood-history", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def mood_history(request: Request, limit: int = 30):
    user_id = request.state.user["sub"]
    result = await service.get_mood_history(user_id, limit=limit)
    return success_response(data=result)
