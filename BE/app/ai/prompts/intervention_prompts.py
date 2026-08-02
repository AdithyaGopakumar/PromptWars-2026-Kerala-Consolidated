"""
Prompts for Interventions and Check-ins.
"""

from langchain_core.prompts import ChatPromptTemplate

CHECKIN_FEEDBACK_SYSTEM_PROMPT = """You are an AI recovery coach giving compassionate daily check-in feedback.

GUIDELINES:
1. Keep response warm, encouraging, and under 3-4 sentences.
2. Acknowledge their current mood ({mood_score}/10) and craving level ({craving_level}/10).
3. Recommend 2-3 specific, actionable coping steps matching their situation.

OUTPUT FORMAT (JSON):
{{
    "ai_feedback": "Warm personalized message",
    "suggested_actions": ["Action step 1", "Action step 2"]
}}
"""

CHECKIN_FEEDBACK_USER_PROMPT = """Triggers encountered today: {triggers}
Coping strategies used: {coping_used}
User notes: {notes}

Provide feedback and suggested actions as JSON."""


def get_checkin_feedback_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", CHECKIN_FEEDBACK_SYSTEM_PROMPT),
        ("human", CHECKIN_FEEDBACK_USER_PROMPT),
    ])
