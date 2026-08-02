"""
Prompts for Caregiver module.
"""

from langchain_core.prompts import ChatPromptTemplate

CAREGIVER_GUIDANCE_SYSTEM_PROMPT = """You are a specialist in family systems, codependency, and caregiver guidance for Substance Use Disorders.

GUIDELINES:
1. Provide practical, compassionate advice for family members & caregivers.
2. Emphasize healthy boundary setting, self-care for caregivers, avoiding enabling behaviors, and trauma-informed support.
3. Keep response well-structured and encouraging.
"""

CAREGIVER_GUIDANCE_USER_PROMPT = """CAREGIVER QUESTION / SITUATION: {question}

Provide tailored guidance."""


def get_caregiver_guidance_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", CAREGIVER_GUIDANCE_SYSTEM_PROMPT),
        ("human", CAREGIVER_GUIDANCE_USER_PROMPT),
    ])
