"""
Interventions schemas.
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class CheckInRequest(BaseModel):
    mood_score: int = Field(..., ge=1, le=10, description="1 (lowest) to 10 (highest)")
    energy_level: int = Field(5, ge=1, le=10)
    craving_level: int = Field(0, ge=0, le=10)
    triggers_encountered: list[str] = Field(default_factory=list)
    coping_mechanisms_used: list[str] = Field(default_factory=list)
    notes: str = ""


class CheckInResponse(BaseModel):
    id: str
    mood_score: int
    craving_level: int
    ai_feedback: str
    suggested_actions: list[str]
    logged_at: datetime


class MoodHistoryResponse(BaseModel):
    logs: list[dict[str, Any]]
    average_mood: float
    average_craving: float
    total_logs: int
