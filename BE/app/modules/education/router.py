"""
Education module router.
"""

from fastapi import APIRouter, Depends, File, Request, UploadFile
from starlette import status

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.modules.education.schemas import QuestionRequest
from app.modules.education import service

router = APIRouter(prefix="/education", tags=["Education"])


@router.post("/ask")
@limiter.limit("30/minute")
async def ask_question(request: Request, body: QuestionRequest):
    result = await service.ask_question(body.question)
    return success_response(data=result)


@router.post("/resources/upload", dependencies=[Depends(require_auth)])
@limiter.limit("10/minute")
async def upload_resource(request: Request, file: UploadFile = File(...)):
    result = await service.upload_resource(file)
    return success_response(data=result, status_code=status.HTTP_201_CREATED)


@router.get("/topics")
@limiter.limit("60/minute")
async def get_topics(request: Request):
    return success_response(data={"topics": service.get_topics()})
