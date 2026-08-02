"""
Caregiver module router.
"""

from fastapi import APIRouter, Depends, Request
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.core.exceptions import APIException
from app.modules.caregiver.schemas import LinkUserRequest, CaregiverGuidanceRequest
from app.modules.caregiver import service

router = APIRouter(prefix="/caregiver", tags=["Caregiver"])


@router.post("/link", dependencies=[Depends(require_auth)])
@limiter.limit("20/minute")
async def link_user(request: Request, body: LinkUserRequest):
    caregiver_id = request.state.user["sub"]
    try:
        result = await service.link_user_by_code(caregiver_id, body.linking_code)
        return success_response(data=result)
    except ValueError as e:
        raise APIException(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="LINKING_FAILED",
            message=str(e),
        )


@router.get("/alerts", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def get_alerts(request: Request):
    caregiver_id = request.state.user["sub"]
    result = await service.get_caregiver_alerts(caregiver_id)
    return success_response(data={"alerts": result})


@router.post("/guidance", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def get_guidance(request: Request, body: CaregiverGuidanceRequest):
    result = await service.get_guidance(body.question)
    return success_response(data=result)
