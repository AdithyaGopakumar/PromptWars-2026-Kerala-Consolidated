"""
Auth service — registration, login, JWT issuance, profile CRUD.
"""

import logging
import random
import string
from datetime import datetime, timezone, timedelta
from typing import Optional

import bcrypt
import jwt
from bson import ObjectId

from app.core.config import get_settings
from app.db.database import get_collection
from app.models.user import USER_COLLECTION, User

logger = logging.getLogger(__name__)

JWT_SECRET = "recovery-ai-super-secret-jwt-key-2026"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 72


def _hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def _verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def create_access_token(user_id: str, email: str, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRATION_HOURS)
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "exp": expire,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except Exception as e:
        logger.warning("JWT decode error: %s", e)
        return None


def _generate_linking_code() -> str:
    return "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def _get_users_collection():
    return get_collection(USER_COLLECTION)


async def register_user(
    name: str,
    email: str,
    password: str,
    role: str = "user",
    substance_types: list[str] = None,
) -> dict:
    collection = _get_users_collection()
    
    # Check if user exists
    existing = await collection.find_one({"email": email.lower()})
    if existing:
        raise ValueError("User with this email already exists")

    hashed_pw = _hash_password(password)
    linking_code = _generate_linking_code() if role == "user" else None

    now = datetime.now(timezone.utc)
    user_doc = {
        "name": name,
        "email": email.lower(),
        "password_hash": hashed_pw,
        "role": role,
        "substance_types": substance_types or [],
        "sobriety_start_date": now if role == "user" else None,
        "triggers": [],
        "coping_mechanisms": [],
        "linked_user_ids": [],
        "linking_code": linking_code,
        "emergency_contacts": [],
        "preferred_voice": "alloy",
        "notifications_enabled": True,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }

    result = await collection.insert_one(user_doc)
    user_id = str(result.inserted_id)

    token = create_access_token(user_id, email.lower(), role)
    logger.info("User registered: %s (%s)", email, role)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user_id,
        "name": name,
        "email": email.lower(),
        "role": role,
    }


async def login_user(email: str, password: str) -> dict:
    collection = _get_users_collection()
    user = await collection.find_one({"email": email.lower()})
    
    if not user:
        raise ValueError("Invalid email or password")

    if not _verify_password(password, user["password_hash"]):
        raise ValueError("Invalid email or password")

    user_id = str(user["_id"])
    token = create_access_token(user_id, user["email"], user.get("role", "user"))

    logger.info("User logged in: %s", email)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user_id": user_id,
        "name": user["name"],
        "email": user["email"],
        "role": user.get("role", "user"),
    }


async def get_user_by_id(user_id: str) -> Optional[dict]:
    collection = _get_users_collection()
    try:
        doc = await collection.find_one({"_id": ObjectId(user_id)})
        if doc:
            return _format_user(doc)
    except Exception:
        pass
    return None


async def update_user_profile(user_id: str, updates: dict) -> Optional[dict]:
    collection = _get_users_collection()
    filtered = {k: v for k, v in updates.items() if v is not None}
    filtered["updated_at"] = datetime.now(timezone.utc)

    result = await collection.find_one_and_update(
        {"_id": ObjectId(user_id)},
        {"$set": filtered},
        return_document=True,
    )
    if result:
        return _format_user(result)
    return None


async def update_emergency_contacts(user_id: str, contacts: list[dict]) -> Optional[dict]:
    collection = _get_users_collection()
    result = await collection.find_one_and_update(
        {"_id": ObjectId(user_id)},
        {
            "$set": {
                "emergency_contacts": contacts,
                "updated_at": datetime.now(timezone.utc),
            }
        },
        return_document=True,
    )
    if result:
        return _format_user(result)
    return None


def _format_user(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "email": doc.get("email", ""),
        "role": doc.get("role", "user"),
        "substance_types": doc.get("substance_types", []),
        "sobriety_start_date": doc.get("sobriety_start_date"),
        "triggers": doc.get("triggers", []),
        "coping_mechanisms": doc.get("coping_mechanisms", []),
        "linked_user_ids": doc.get("linked_user_ids", []),
        "linking_code": doc.get("linking_code"),
        "emergency_contacts": doc.get("emergency_contacts", []),
        "preferred_voice": doc.get("preferred_voice", "alloy"),
        "notifications_enabled": doc.get("notifications_enabled", True),
    }
