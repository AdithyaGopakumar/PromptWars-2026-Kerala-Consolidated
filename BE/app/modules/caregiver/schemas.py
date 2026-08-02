"""
Caregiver module schemas.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class LinkUserRequest(BaseModel):
    linking_code: str = Field(..., min_length=4, description="6-character linking code of the person in recovery")


class CaregiverGuidanceRequest(BaseModel):
    question: str = Field(..., min_length=3)


class CaregiverGuidanceResponse(BaseModel):
    guidance: str
    suggested_resources: list[str]
