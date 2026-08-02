"""
Pydantic schemas for Auth module.
"""

from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2)
    email: str = Field(..., description="Valid email address")
    password: str = Field(..., min_length=6)
    role: str = Field("user", description="'user' or 'caregiver'")
    substance_types: list[str] = Field(default_factory=list)


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    name: str
    email: str
    role: str


class EmergencyContactSchema(BaseModel):
    name: str
    relationship: str
    phone: str
    email: Optional[str] = ""
    is_primary: bool = False


class UserProfileResponse(BaseModel):
    id: str
    name: str
    email: str
    role: str
    substance_types: list[str]
    sobriety_start_date: Optional[datetime]
    triggers: list[str]
    coping_mechanisms: list[str]
    linked_user_ids: list[str]
    linking_code: Optional[str]
    emergency_contacts: list[dict[str, Any]]
    preferred_voice: str
    notifications_enabled: bool


class ProfileUpdateRequest(BaseModel):
    name: Optional[str] = None
    substance_types: Optional[list[str]] = None
    sobriety_start_date: Optional[datetime] = None
    triggers: Optional[list[str]] = None
    coping_mechanisms: Optional[list[str]] = None
    preferred_voice: Optional[str] = None
    notifications_enabled: Optional[bool] = None


class EmergencyContactsUpdateRequest(BaseModel):
    contacts: list[EmergencyContactSchema]
