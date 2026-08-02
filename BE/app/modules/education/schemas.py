"""
Education module schemas.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(..., min_length=3, description="Educational question regarding recovery, SUD, coping, or health")


class EducationResponse(BaseModel):
    answer: str
    sources: list[dict[str, Any]]
    chunks_used: int
