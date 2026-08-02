"""
Companion service — manages chat sessions and invokes LangGraph companion graph.
"""

import logging
from datetime import datetime, timezone
from typing import Optional

from bson import ObjectId
from langchain_core.messages import HumanMessage, AIMessage

from app.ai.graphs.companion_graph import companion_app
from app.db.database import get_collection
from app.models.user import SESSIONS_COLLECTION, USER_COLLECTION

logger = logging.getLogger(__name__)


def _get_sessions_col():
    return get_collection(SESSIONS_COLLECTION)


def _get_users_col():
    return get_collection(USER_COLLECTION)


async def send_message(user_id: str, message: str, session_id: Optional[str] = None) -> dict:
    users_col = _get_users_col()
    sessions_col = _get_sessions_col()

    # Load user context
    user = await users_col.find_one({"_id": ObjectId(user_id)})
    if not user:
        user_name = "Friend"
        sobriety_info = "In recovery"
        triggers = "Stress"
        coping = "Breathing exercises"
    else:
        user_name = user.get("name", "Friend")
        sobriety_date = user.get("sobriety_start_date")
        sobriety_info = f"Sobriety start: {sobriety_date.strftime('%Y-%m-%d')}" if sobriety_date else "In active recovery"
        triggers = ", ".join(user.get("triggers", [])) or "Stress, anxiety"
        coping = ", ".join(user.get("coping_mechanisms", [])) or "Deep breathing, calling a friend"

    # Get or create session
    session = None
    if session_id:
        try:
            session = await sessions_col.find_one({"_id": ObjectId(session_id), "user_id": user_id})
        except Exception:
            pass

    now = datetime.now(timezone.utc)
    if not session:
        session_doc = {
            "user_id": user_id,
            "title": f"Chat {now.strftime('%b %d, %H:%M')}",
            "status": "active",
            "messages": [],
            "summary": "",
            "detected_mood": "neutral",
            "crisis_flag": False,
            "started_at": now,
            "updated_at": now,
        }
        res = await sessions_col.insert_one(session_doc)
        session_id = str(res.inserted_id)
        existing_messages = []
    else:
        session_id = str(session["_id"])
        existing_messages = session.get("messages", [])

    # Format history for LangGraph
    history_langchain = []
    for m in existing_messages[-10:]:  # Keep last 10 messages for context
        if m.get("sender") == "user":
            history_langchain.append(HumanMessage(content=m["content"]))
        else:
            history_langchain.append(AIMessage(content=m["content"]))

    history_langchain.append(HumanMessage(content=message))

    # Invoke LangGraph
    initial_state = {
        "messages": history_langchain,
        "user_name": user_name,
        "sobriety_info": sobriety_info,
        "user_triggers": triggers,
        "coping_mechanisms": coping,
        "is_crisis": False,
        "severity": "low",
        "crisis_type": "none",
        "suggested_actions": [],
    }

    final_state = await companion_app.ainvoke(initial_state)

    reply_msg = final_state["messages"][-1].content
    is_crisis = final_state.get("is_crisis", False)
    severity = final_state.get("severity", "low")
    suggested_actions = final_state.get("suggested_actions", [])

    # Update session in MongoDB
    new_user_msg = {"sender": "user", "content": message, "timestamp": now}
    new_ai_msg = {"sender": "assistant", "content": reply_msg, "timestamp": datetime.now(timezone.utc)}

    await sessions_col.update_one(
        {"_id": ObjectId(session_id)},
        {
            "$push": {"messages": {"$each": [new_user_msg, new_ai_msg]}},
            "$set": {
                "crisis_flag": is_crisis,
                "updated_at": datetime.now(timezone.utc),
            },
        },
    )

    return {
        "session_id": session_id,
        "reply": reply_msg,
        "sender": "assistant",
        "crisis_flag": is_crisis,
        "severity": severity,
        "suggested_actions": suggested_actions,
        "timestamp": datetime.now(timezone.utc),
    }


async def list_sessions(user_id: str) -> list[dict]:
    sessions_col = _get_sessions_col()
    cursor = sessions_col.find({"user_id": user_id}).sort("updated_at", -1)
    sessions = []
    async for doc in cursor:
        sessions.append({
            "id": str(doc["_id"]),
            "title": doc.get("title", "Session"),
            "status": doc.get("status", "active"),
            "messages_count": len(doc.get("messages", [])),
            "crisis_flag": doc.get("crisis_flag", False),
            "started_at": doc.get("started_at"),
            "updated_at": doc.get("updated_at"),
        })
    return sessions


async def get_session_detail(user_id: str, session_id: str) -> Optional[dict]:
    sessions_col = _get_sessions_col()
    doc = await sessions_col.find_one({"_id": ObjectId(session_id), "user_id": user_id})
    if doc:
        return {
            "id": str(doc["_id"]),
            "title": doc.get("title", "Session"),
            "status": doc.get("status", "active"),
            "messages": doc.get("messages", []),
            "detected_mood": doc.get("detected_mood", "neutral"),
            "crisis_flag": doc.get("crisis_flag", False),
            "started_at": doc.get("started_at"),
        }
    return None
