"""
Recovery models: SafetyPlan, MoodLog, CrisisEvent.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import Field

from app.models.base import MongoDocument


class SafetyPlan(MongoDocument):
    """
    Personalized safety plan for crisis prevention.
    """
    user_id: str
    warning_signs: list[str] = Field(default_factory=list)
    internal_coping_strategies: list[str] = Field(default_factory=list)
    people_for_distraction: list[dict[str, str]] = Field(default_factory=list)  # [{name, contact}]
    people_for_help: list[dict[str, str]] = Field(default_factory=list)        # [{name, contact}]
    professionals_for_help: list[dict[str, str]] = Field(default_factory=list) # [{name, role, contact}]
    making_environment_safe: list[str] = Field(default_factory=list)
    reasons_for_living: list[str] = Field(default_factory=list)
    ai_enhancements: list[str] = Field(default_factory=list)


class MoodLog(MongoDocument):
    """
    Daily check-in and mood log entry.
    """
    user_id: str
    mood_score: int = 5  # 1 to 10 scale
    energy_level: int = 5
    craving_level: int = 0  # 0 to 10 scale
    triggers_encountered: list[str] = Field(default_factory=list)
    coping_mechanisms_used: list[str] = Field(default_factory=list)
    notes: str = ""
    ai_feedback: str = ""
    suggested_actions: list[str] = Field(default_factory=list)
    logged_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CrisisEvent(MongoDocument):
    """
    Recorded crisis event when panic button or severe crisis is triggered.
    """
    user_id: str
    severity: str = "critical"  # "low", "medium", "high", "critical"
    situation_type: str = "panic"  # "panic", "craving", "relapse", "emotional_crisis"
    emergency_script_used: str = ""
    location: Optional[str] = None
    caregivers_notified: list[str] = Field(default_factory=list)
    status: str = "active"  # "active", "resolved", "escalated"
    resolution_notes: str = ""
    triggered_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    resolved_at: Optional[datetime] = None


SAFETY_PLANS_COLLECTION = "safety_plans"
MOOD_LOGS_COLLECTION = "mood_logs"
CRISIS_EVENTS_COLLECTION = "crisis_events"
