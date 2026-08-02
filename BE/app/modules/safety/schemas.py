"""
Safety Planning schemas.
"""

from typing import Any, Optional
from pydantic import BaseModel, Field


class SafetyPlanRequest(BaseModel):
    warning_signs: list[str] = Field(default_factory=list)
    internal_coping_strategies: list[str] = Field(default_factory=list)
    people_for_distraction: list[dict[str, str]] = Field(default_factory=list)
    people_for_help: list[dict[str, str]] = Field(default_factory=list)
    professionals_for_help: list[dict[str, str]] = Field(default_factory=list)
    making_environment_safe: list[str] = Field(default_factory=list)
    reasons_for_living: list[str] = Field(default_factory=list)


class SafetyPlanResponse(BaseModel):
    user_id: str
    warning_signs: list[str]
    internal_coping_strategies: list[str]
    people_for_distraction: list[dict[str, str]]
    people_for_help: list[dict[str, str]]
    professionals_for_help: list[dict[str, str]]
    making_environment_safe: list[str]
    reasons_for_living: list[str]
    ai_enhancements: list[str]
