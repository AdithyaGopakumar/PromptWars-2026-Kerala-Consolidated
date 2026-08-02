"""
Interventions service — daily check-in, mood history, personalized coping strategies.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from langchain_core.output_parsers import StrOutputParser

from app.ai.prompts.intervention_prompts import get_checkin_feedback_prompt
from app.ai.providers.openai_provider import get_llm
from app.db.database import get_collection
from app.models.recovery import MOOD_LOGS_COLLECTION

logger = logging.getLogger(__name__)


def _get_logs_col():
    return get_collection(MOOD_LOGS_COLLECTION)


async def submit_check_in(
    user_id: str,
    mood_score: int,
    energy_level: int = 5,
    craving_level: int = 0,
    triggers: list[str] = None,
    coping_used: list[str] = None,
    notes: str = "",
) -> dict:
    prompt = get_checkin_feedback_prompt()
    llm = get_llm(temperature=0.4)
    chain = prompt | llm | StrOutputParser()

    triggers_str = ", ".join(triggers) if triggers else "None"
    coping_str = ", ".join(coping_used) if coping_used else "None"

    try:
        raw = await chain.ainvoke({
            "mood_score": mood_score,
            "craving_level": craving_level,
            "triggers": triggers_str,
            "coping_used": coping_str,
            "notes": notes or "None",
        })
        start = raw.find("{")
        end = raw.rfind("}") + 1
        parsed = json.loads(raw[start:end])
        ai_feedback = parsed.get("ai_feedback", "Thank you for checking in today!")
        suggested_actions = parsed.get("suggested_actions", ["Take a short walk", "Stay hydrated"])
    except Exception as e:
        logger.warning("Error generating check-in feedback: %s", e)
        ai_feedback = "Great job logging your progress today. Every day in recovery is a step forward!"
        suggested_actions = ["Practice 5 minutes of mindful breathing", "Connect with a supportive friend"]

    now = datetime.now(timezone.utc)
    doc = {
        "user_id": user_id,
        "mood_score": mood_score,
        "energy_level": energy_level,
        "craving_level": craving_level,
        "triggers_encountered": triggers or [],
        "coping_mechanisms_used": coping_used or [],
        "notes": notes,
        "ai_feedback": ai_feedback,
        "suggested_actions": suggested_actions,
        "logged_at": now,
    }

    logs_col = _get_logs_col()
    res = await logs_col.insert_one(doc)

    return {
        "id": str(res.inserted_id),
        "mood_score": mood_score,
        "craving_level": craving_level,
        "ai_feedback": ai_feedback,
        "suggested_actions": suggested_actions,
        "logged_at": now,
    }


async def get_mood_history(user_id: str, limit: int = 30) -> dict:
    logs_col = _get_logs_col()
    cursor = logs_col.find({"user_id": user_id}).sort("logged_at", -1).limit(limit)

    logs = []
    total_mood = 0
    total_craving = 0

    async for doc in cursor:
        m = doc.get("mood_score", 5)
        c = doc.get("craving_level", 0)
        total_mood += m
        total_craving += c

        logs.append({
            "id": str(doc["_id"]),
            "mood_score": m,
            "energy_level": doc.get("energy_level", 5),
            "craving_level": c,
            "triggers": doc.get("triggers_encountered", []),
            "coping": doc.get("coping_mechanisms_used", []),
            "notes": doc.get("notes", ""),
            "ai_feedback": doc.get("ai_feedback", ""),
            "logged_at": doc.get("logged_at"),
        })

    count = len(logs)
    avg_mood = round(total_mood / count, 1) if count > 0 else 0.0
    avg_craving = round(total_craving / count, 1) if count > 0 else 0.0

    return {
        "logs": logs,
        "average_mood": avg_mood,
        "average_craving": avg_craving,
        "total_logs": count,
    }
