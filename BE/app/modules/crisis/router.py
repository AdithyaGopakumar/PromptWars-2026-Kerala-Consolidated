"""
Crisis module router.
"""

from fastapi import APIRouter, Depends, Request
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.modules.crisis.schemas import PanicButtonRequest, EmergencyScriptRequest
from app.modules.crisis import service

router = APIRouter(prefix="/crisis", tags=["Crisis"])


@router.post("/panic", dependencies=[Depends(require_auth)])
@limiter.limit("20/minute")
async def trigger_panic(request: Request, body: PanicButtonRequest):
    user_id = request.state.user["sub"]
    result = await service.trigger_panic_button(user_id, location=body.location)
    return success_response(data=result, status_code=status.HTTP_201_CREATED)


@router.post("/emergency-script", dependencies=[Depends(require_auth)])
@limiter.limit("20/minute")
async def generate_script(request: Request, body: EmergencyScriptRequest):
    user_id = request.state.user["sub"]
    result = await service.generate_crisis_response(
        user_id,
        situation_type=body.situation_type,
        location=body.location,
    )
    return success_response(data=result, status_code=status.HTTP_201_CREATED)


@router.get("/hotlines")
@limiter.limit("60/minute")
async def get_hotlines(request: Request):
    return success_response(data={"hotlines": service.NATIONAL_HOTLINES})


@router.get("/history", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def get_history(request: Request):
    user_id = request.state.user["sub"]
    result = await service.get_crisis_history(user_id)
    return success_response(data={"events": result})
