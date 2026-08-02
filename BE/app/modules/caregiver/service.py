"""
Caregiver service — linking accounts, crisis alerts for caregivers, AI caregiver guidance.
"""

import logging
from typing import Optional

from bson import ObjectId
from langchain_core.output_parsers import StrOutputParser

from app.ai.prompts.caregiver_prompts import get_caregiver_guidance_prompt
from app.ai.providers.openai_provider import get_llm
from app.db.database import get_collection
from app.models.recovery import CRISIS_EVENTS_COLLECTION
from app.models.user import USER_COLLECTION

logger = logging.getLogger(__name__)


async def link_user_by_code(caregiver_id: str, linking_code: str) -> dict:
    users_col = get_collection(USER_COLLECTION)
    user = await users_col.find_one({"linking_code": linking_code.upper().strip()})

    if not user:
        raise ValueError("Invalid linking code. Please verify with your loved one.")

    target_user_id = str(user["_id"])

    # Link user to caregiver
    await users_col.update_one(
        {"_id": ObjectId(caregiver_id)},
        {"$addToSet": {"linked_user_ids": target_user_id}},
    )

    # Link caregiver to user
    await users_col.update_one(
        {"_id": ObjectId(target_user_id)},
        {"$addToSet": {"linked_user_ids": caregiver_id}},
    )

    return {
        "status": "linked",
        "user_name": user.get("name"),
        "user_id": target_user_id,
    }


async def get_caregiver_alerts(caregiver_id: str) -> list[dict]:
    users_col = get_collection(USER_COLLECTION)
    crisis_col = get_collection(CRISIS_EVENTS_COLLECTION)

    caregiver = await users_col.find_one({"_id": ObjectId(caregiver_id)})
    if not caregiver:
        return []

    linked_ids = caregiver.get("linked_user_ids", [])
    if not linked_ids:
        return []

    cursor = crisis_col.find({"user_id": {"$in": linked_ids}}).sort("triggered_at", -1)

    alerts = []
    async for doc in cursor:
        user_info = await users_col.find_one({"_id": ObjectId(doc["user_id"])})
        name = user_info.get("name", "Loved One") if user_info else "Loved One"
        alerts.append({
            "id": str(doc["_id"]),
            "user_id": doc["user_id"],
            "user_name": name,
            "severity": doc.get("severity"),
            "situation_type": doc.get("situation_type"),
            "triggered_at": doc.get("triggered_at"),
            "status": doc.get("status"),
        })

    return alerts


async def get_guidance(question: str) -> dict:
    prompt = get_caregiver_guidance_prompt()
    llm = get_llm(temperature=0.5)
    chain = prompt | llm | StrOutputParser()

    try:
        guidance = await chain.ainvoke({"question": question})
    except Exception as e:
        logger.error("Error generating caregiver guidance: %s", e)
        guidance = "Supporting someone in recovery requires patience and firm, loving boundaries. Encourage professional help while maintaining your own well-being."

    return {
        "guidance": guidance,
        "suggested_resources": [
            "Al-Anon / Nar-Anon Family Groups",
            "SAMHSA Family Support Guide",
            "Setting Healthy Boundaries Checklist",
        ],
    }
