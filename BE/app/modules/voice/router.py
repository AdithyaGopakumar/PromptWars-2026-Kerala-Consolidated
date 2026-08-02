"""
Voice module router.
"""

from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from app.core.middleware.auth import require_auth
from app.core.middleware.rate_limiter import limiter
from app.core.responses import success_response
from app.modules.voice import service

router = APIRouter(prefix="/voice", tags=["Voice"])


class SynthesizeRequest(BaseModel):
    text: str = Field(..., min_length=1)
    voice: str = Field("alloy", description="alloy, echo, fable, onyx, nova, shimmer")


@router.post("/transcribe", dependencies=[Depends(require_auth)])
@limiter.limit("20/minute")
async def transcribe(request: Request, file: UploadFile = File(...)):
    text = await service.transcribe_audio(file)
    return success_response(data={"transcript": text})


@router.post("/synthesize", dependencies=[Depends(require_auth)])
@limiter.limit("20/minute")
async def synthesize(request: Request, body: SynthesizeRequest):
    file_path = await service.synthesize_speech(body.text, voice=body.voice)
    return FileResponse(file_path, media_type="audio/mpeg", filename="response.mp3")
