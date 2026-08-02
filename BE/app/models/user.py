"""
User and Session models for MongoDB.
"""

from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import Field, EmailStr

from app.models.base import MongoDocument


class EmergencyContact(MongoDocument):
    name: str = ""
    relationship: str = ""
    phone: str = ""
    email: str = ""
    is_primary: bool = False


class User(MongoDocument):
    """
    User model representing an individual in recovery or a caregiver.
    """
    name: str = ""
    email: str = ""
    password_hash: str = ""
    role: str = "user"  # "user" or "caregiver"
    
    # Recovery Details (if role == "user")
    substance_types: list[str] = Field(default_factory=list)
    sobriety_start_date: Optional[datetime] = None
    triggers: list[str] = Field(default_factory=list)
    coping_mechanisms: list[str] = Field(default_factory=list)
    
    # Caregiver Details
    linked_user_ids: list[str] = Field(default_factory=list)
    linking_code: Optional[str] = None  # Code for caregivers to link to this user
    
    # Contacts
    emergency_contacts: list[dict[str, Any]] = Field(default_factory=list)
    
    # Preferences
    preferred_voice: str = "alloy"
    notifications_enabled: bool = True
    is_active: bool = True


class ChatMessage(MongoDocument):
    sender: str = "user"  # "user", "assistant", "system"
    content: str = ""
    audio_url: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)


class UserSession(MongoDocument):
    """
    Represents a conversation session with the AI companion.
    """
    user_id: str
    title: str = "Recovery Session"
    status: str = "active"  # "active", "closed"
    messages: list[dict[str, Any]] = Field(default_factory=list)
    summary: str = ""
    detected_mood: str = "neutral"
    crisis_flag: bool = False
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    ended_at: Optional[datetime] = None


USER_COLLECTION = "users"
SESSIONS_COLLECTION = "user_sessions"
