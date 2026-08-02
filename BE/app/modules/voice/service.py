"""
Voice service — Speech-To-Text (OpenAI Whisper) and Text-To-Speech (OpenAI TTS).
"""

import logging
import os
import uuid

import aiofiles
from openai import AsyncOpenAI
from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _get_openai_client() -> AsyncOpenAI:
    settings = get_settings()
    return AsyncOpenAI(api_key=settings.OPENAI_API_KEY)


async def transcribe_audio(file) -> str:
    settings = get_settings()
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1] or ".mp3"
    temp_path = os.path.join(settings.UPLOAD_DIR, f"temp_{file_id}{ext}")

    async with aiofiles.open(temp_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    client = _get_openai_client()

    try:
        with open(temp_path, "rb") as audio_f:
            transcript_res = await client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_f,
            )
        text = transcript_res.text
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return text


async def synthesize_speech(text: str, voice: str = "alloy") -> str:
    settings = get_settings()
    client = _get_openai_client()

    file_id = str(uuid.uuid4())
    output_path = os.path.join(settings.UPLOAD_DIR, f"tts_{file_id}.mp3")

    response = await client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=text[:4000],  # Max chars
    )

    async with aiofiles.open(output_path, "wb") as f:
        await f.write(response.content)

    return output_path
