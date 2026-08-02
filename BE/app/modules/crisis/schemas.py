"""
Crisis module schemas.
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


class PanicButtonRequest(BaseModel):
    location: Optional[str] = "Unknown"


class EmergencyScriptRequest(BaseModel):
    situation_type: str = Field("panic", description="panic, craving, relapse, overdose_witness, emotional_crisis")
    location: Optional[str] = "Unknown"


class CrisisEventResponse(BaseModel):
    id: str
    severity: str
    situation_type: str
    emergency_script: str
    hotlines: list[dict[str, str]]
    caregivers_notified: list[str]
    triggered_at: datetime
