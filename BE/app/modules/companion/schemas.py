"""
Companion schemas.
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class ChatMessageSchema(BaseModel):
    sender: str
    content: str
    audio_url: Optional[str] = None
    timestamp: datetime


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    sender: str = "assistant"
    crisis_flag: bool = False
    severity: str = "low"
    suggested_actions: list[str] = Field(default_factory=list)
    timestamp: datetime


class SessionResponse(BaseModel):
    id: str
    title: str
    status: str
    messages: list[dict[str, Any]]
    detected_mood: str
    crisis_flag: bool
    started_at: datetime
