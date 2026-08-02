"""
Base models for MongoDB documents.

Provides reusable Pydantic models with ObjectId handling,
timestamps, and serialization helpers for MongoDB documents.
"""

from datetime import datetime, timezone
from typing import Any, Optional

from bson import ObjectId
from pydantic import BaseModel, Field, field_validator, field_serializer


class PyObjectId(ObjectId):
    """Custom ObjectId type that works with Pydantic v2."""

    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v: Any) -> ObjectId:
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str) and ObjectId.is_valid(v):
            return ObjectId(v)
        raise ValueError(f"Invalid ObjectId: {v}")


class MongoDocument(BaseModel):
    """
    Base model for all MongoDB documents.

    Provides:
        - `id` field mapped from MongoDB's `_id`
        - `created_at` / `updated_at` timestamps
        - JSON serialization with string IDs
    """

    id: Optional[str] = Field(default=None, alias="_id")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = {
        "populate_by_name": True,
        "arbitrary_types_allowed": True,
        "json_encoders": {ObjectId: str},
    }

    @field_validator("id", mode="before")
    @classmethod
    def convert_objectid(cls, v: Any) -> Optional[str]:
        """Convert ObjectId to string for serialization."""
        if isinstance(v, ObjectId):
            return str(v)
        return v

    def to_mongo(self) -> dict:
        """
        Convert to a MongoDB-compatible dict for insertion.

        Excludes `id` (MongoDB generates `_id` on insert)
        and converts datetimes properly.
        """
        data = self.model_dump(by_alias=True, exclude={"id"}, exclude_none=True)
        data.pop("_id", None)
        data["updated_at"] = datetime.now(timezone.utc)
        return data

    @classmethod
    def from_mongo(cls, doc: dict) -> "MongoDocument":
        """
        Create a model instance from a MongoDB document.

        Converts `_id` ObjectId to string.
        """
        if doc is None:
            return None
        if "_id" in doc:
            doc["_id"] = str(doc["_id"])
        return cls(**doc)
