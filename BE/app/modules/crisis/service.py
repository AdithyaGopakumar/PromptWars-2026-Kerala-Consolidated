"""
Crisis service — Panic button execution, emergency script generation, hotline routing.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from langchain_core.output_parsers import StrOutputParser

from app.ai.prompts.crisis_prompts import get_emergency_script_prompt
from app.ai.providers.openai_provider import get_llm
from app.db.database import get_collection
from app.models.recovery import CRISIS_EVENTS_COLLECTION, SAFETY_PLANS_COLLECTION
from app.models.user import USER_COLLECTION

logger = logging.getLogger(__name__)

NATIONAL_HOTLINES = [
    {"name": "National Suicide & Crisis Lifeline", "number": "988", "description": "Call or Text 24/7"},
    {"name": "SAMHSA National Helpline", "number": "1-800-662-4357", "description": "Substance abuse & mental health support"},
    {"name": "Crisis Text Line", "number": "Text HOME to 741741", "description": "Free 24/7 crisis support by text"},
    {"name": "Emergency Services", "number": "911", "description": "Immediate medical emergency / overdose"},
]


async def trigger_panic_button(user_id: str, location: Optional[str] = "Unknown") -> dict:
    return await generate_crisis_response(user_id, situation_type="panic", location=location)


async def generate_crisis_response(
    user_id: str,
    situation_type: str = "panic",
    location: Optional[str] = "Unknown",
) -> dict:
    users_col = get_collection(USER_COLLECTION)
    safety_col = get_collection(SAFETY_PLANS_COLLECTION)
    crisis_col = get_collection(CRISIS_EVENTS_COLLECTION)

    user = await users_col.find_one({"_id": ObjectId(user_id)})
    safety_plan = await safety_col.find_one({"user_id": user_id})

    internal_coping = "1. Deep slow breathing (4-7-8 method)\n2. Wash face with cold water\n3. Sit down safely"
    emergency_contacts_str = "None specified"
    reasons_str = "Your life, health, and future"

    if safety_plan:
        if safety_plan.get("internal_coping_strategies"):
            internal_coping = ", ".join(safety_plan["internal_coping_strategies"])
        if safety_plan.get("reasons_for_living"):
            reasons_str = ", ".join(safety_plan["reasons_for_living"])

    if user and user.get("emergency_contacts"):
        contacts = user["emergency_contacts"]
        emergency_contacts_str = ", ".join(f"{c.get('name')} ({c.get('phone')})" for c in contacts)

    # Generate LLM emergency script
    prompt = get_emergency_script_prompt()
    llm = get_llm(temperature=0.3)
    chain = prompt | llm | StrOutputParser()

    try:
        script = await chain.ainvoke({
            "internal_coping": internal_coping,
            "emergency_contacts": emergency_contacts_str,
            "reasons_for_living": reasons_str,
            "situation_type": situation_type,
            "location": location or "Unknown",
        })
    except Exception as e:
        logger.error("Error generating emergency script: %s", e)
        script = "1. BREATHE: Take 3 slow, deep breaths right now.\n2. SAFETY: Sit down in a safe space.\n3. CALL: Contact 988 or 911 immediately if in physical danger."

    # Notify linked caregivers (mock/flag)
    caregivers_notified = []
    if user and user.get("linked_user_ids"):
        caregivers_notified = user["linked_user_ids"]
        logger.info("Notified caregivers for user %s: %s", user_id, caregivers_notified)

    now = datetime.now(timezone.utc)
    event_doc = {
        "user_id": user_id,
        "severity": "critical" if situation_type in ("panic", "overdose_witness") else "high",
        "situation_type": situation_type,
        "emergency_script_used": script,
        "location": location,
        "caregivers_notified": caregivers_notified,
        "status": "active",
        "resolution_notes": "",
        "triggered_at": now,
    }

    res = await crisis_col.insert_one(event_doc)

    return {
        "id": str(res.inserted_id),
        "severity": event_doc["severity"],
        "situation_type": situation_type,
        "emergency_script": script,
        "hotlines": NATIONAL_HOTLINES,
        "caregivers_notified": caregivers_notified,
        "triggered_at": now,
    }


async def get_crisis_history(user_id: str) -> list[dict]:
    crisis_col = get_collection(CRISIS_EVENTS_COLLECTION)
    cursor = crisis_col.find({"user_id": user_id}).sort("triggered_at", -1)
    events = []
    async for doc in cursor:
        events.append({
            "id": str(doc["_id"]),
            "severity": doc.get("severity"),
            "situation_type": doc.get("situation_type"),
            "emergency_script": doc.get("emergency_script_used"),
            "status": doc.get("status"),
            "triggered_at": doc.get("triggered_at"),
        })
    return events
