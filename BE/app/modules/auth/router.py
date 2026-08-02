"""
Auth module routes.
"""

from fastapi import APIRouter, Depends, Request
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.core.exceptions import APIException, NotFoundException
from app.modules.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    ProfileUpdateRequest,
    EmergencyContactsUpdateRequest,
)
from app.modules.auth import service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
@limiter.limit("20/minute")
async def register(request: Request, body: RegisterRequest):
    try:
        result = await service.register_user(
            name=body.name,
            email=body.email,
            password=body.password,
            role=body.role,
            substance_types=body.substance_types,
        )
        return success_response(data=result, status_code=status.HTTP_201_CREATED)
    except ValueError as e:
        raise APIException(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="REGISTRATION_FAILED",
            message=str(e),
        )


@router.post("/login")
@limiter.limit("30/minute")
async def login(request: Request, body: LoginRequest):
    try:
        result = await service.login_user(email=body.email, password=body.password)
        return success_response(data=result)
    except ValueError as e:
        raise APIException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="INVALID_CREDENTIALS",
            message=str(e),
        )


@router.get("/profile", dependencies=[Depends(require_auth)])
@limiter.limit("60/minute")
async def get_profile(request: Request):
    user_id = request.state.user["sub"]
    profile = await service.get_user_by_id(user_id)
    if not profile:
        raise NotFoundException("User profile not found")
    return success_response(data=profile)


@router.put("/profile", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def update_profile(request: Request, body: ProfileUpdateRequest):
    user_id = request.state.user["sub"]
    updated = await service.update_user_profile(user_id, body.model_dump(exclude_none=True))
    if not updated:
        raise NotFoundException("User profile not found")
    return success_response(data=updated)


@router.put("/emergency-contacts", dependencies=[Depends(require_auth)])
@limiter.limit("30/minute")
async def update_emergency_contacts(request: Request, body: EmergencyContactsUpdateRequest):
    user_id = request.state.user["sub"]
    contacts_data = [c.model_dump() for c in body.contacts]
    updated = await service.update_emergency_contacts(user_id, contacts_data)
    if not updated:
        raise NotFoundException("User profile not found")
    return success_response(data=updated)
