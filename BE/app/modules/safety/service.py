"""
Safety Planning service — create, retrieve, update, and AI-enhance safety plans.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from langchain_core.output_parsers import StrOutputParser

from app.ai.providers.openai_provider import get_llm
from app.db.database import get_collection
from app.models.recovery import SAFETY_PLANS_COLLECTION

logger = logging.getLogger(__name__)


def _get_plans_col():
    return get_collection(SAFETY_PLANS_COLLECTION)


async def create_or_update_plan(user_id: str, data: dict) -> dict:
    plans_col = _get_plans_col()

    # AI Enhancements/suggestions
    ai_suggestions = await _generate_ai_suggestions(data)

    now = datetime.now(timezone.utc)
    plan_doc = {
        "user_id": user_id,
        "warning_signs": data.get("warning_signs", []),
        "internal_coping_strategies": data.get("internal_coping_strategies", []),
        "people_for_distraction": data.get("people_for_distraction", []),
        "people_for_help": data.get("people_for_help", []),
        "professionals_for_help": data.get("professionals_for_help", []),
        "making_environment_safe": data.get("making_environment_safe", []),
        "reasons_for_living": data.get("reasons_for_living", []),
        "ai_enhancements": ai_suggestions,
        "updated_at": now,
    }

    result = await plans_col.find_one_and_update(
        {"user_id": user_id},
        {"$set": plan_doc, "$setOnInsert": {"created_at": now}},
        upsert=True,
        return_document=True,
    )

    return _format_plan(result)


async def get_plan(user_id: str) -> Optional[dict]:
    plans_col = _get_plans_col()
    doc = await plans_col.find_one({"user_id": user_id})
    if doc:
        return _format_plan(doc)
    return None


async def _generate_ai_suggestions(plan_data: dict) -> list[str]:
    llm = get_llm(temperature=0.4)
    prompt = f"""Review this user safety plan for substance recovery and suggest 2-3 practical, evidence-based enhancements:

Warning Signs: {plan_data.get('warning_signs')}
Internal Coping: {plan_data.get('internal_coping_strategies')}
Environment Safety: {plan_data.get('making_environment_safe')}

Return a JSON array of strings, e.g. ["Suggestion 1", "Suggestion 2"]"""

    try:
        raw = await (llm | StrOutputParser()).ainvoke(prompt)
        start = raw.find("[")
        end = raw.rfind("]") + 1
        return json.loads(raw[start:end])
    except Exception:
        return [
            "Keep emergency contact numbers saved on your phone lock screen or speed dial",
            "Identify 2 safe, substance-free public spaces nearby (e.g. library, park, coffee shop)",
        ]


def _format_plan(doc: dict) -> dict:
    return {
        "user_id": doc.get("user_id"),
        "warning_signs": doc.get("warning_signs", []),
        "internal_coping_strategies": doc.get("internal_coping_strategies", []),
        "people_for_distraction": doc.get("people_for_distraction", []),
        "people_for_help": doc.get("people_for_help", []),
        "professionals_for_help": doc.get("professionals_for_help", []),
        "making_environment_safe": doc.get("making_environment_safe", []),
        "reasons_for_living": doc.get("reasons_for_living", []),
        "ai_enhancements": doc.get("ai_enhancements", []),
    }
