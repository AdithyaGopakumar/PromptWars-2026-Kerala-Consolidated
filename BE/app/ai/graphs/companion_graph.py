"""
LangGraph state graph for the Recovery AI Companion.
"""

import json
import logging
from typing import Annotated, Any, Sequence, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages

from app.ai.providers.openai_provider import get_llm
from app.ai.prompts.companion_prompts import COMPANION_SYSTEM_PROMPT, CRISIS_EVALUATION_PROMPT

logger = logging.getLogger(__name__)


class CompanionState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
    user_name: str
    sobriety_info: str
    user_triggers: str
    coping_mechanisms: str
    is_crisis: bool
    severity: str
    crisis_type: str
    suggested_actions: list[str]


async def evaluate_crisis_node(state: CompanionState) -> dict:
    """Analyze the last user message for crisis markers."""
    messages = state.get("messages", [])
    if not messages:
        return {"is_crisis": False, "severity": "low", "crisis_type": "none"}

    last_user_msg = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            last_user_msg = msg.content
            break

    if not last_user_msg:
        return {"is_crisis": False, "severity": "low", "crisis_type": "none"}

    llm = get_llm(temperature=0.0)
    prompt = CRISIS_EVALUATION_PROMPT.format(user_message=last_user_msg)
    
    try:
        res = await llm.ainvoke(prompt)
        content = res.content
        start = content.find("{")
        end = content.rfind("}") + 1
        data = json.loads(content[start:end])
        return {
            "is_crisis": data.get("is_crisis", False),
            "severity": data.get("severity", "low"),
            "crisis_type": data.get("crisis_type", "none"),
        }
    except Exception as e:
        logger.warning("Crisis evaluation error: %s", e)
        return {"is_crisis": False, "severity": "low", "crisis_type": "none"}


async def generate_response_node(state: CompanionState) -> dict:
    """Generate empathetic companion response based on user context."""
    system_str = COMPANION_SYSTEM_PROMPT.format(
        user_name=state.get("user_name", "Friend"),
        sobriety_info=state.get("sobriety_info", "In active recovery"),
        user_triggers=state.get("user_triggers", "Stress, isolation"),
        coping_mechanisms=state.get("coping_mechanisms", "Deep breathing, calling a friend"),
    )

    is_crisis = state.get("is_crisis", False)
    if is_crisis:
        system_str += "\n\nCRITICAL NOTICE: The user is in elevated distress or potential crisis. Offer immediate grounding, clear 1-2 step guidance, and mention emergency help if needed. Keep response brief and comforting."

    messages = [SystemMessage(content=system_str)] + list(state.get("messages", []))
    llm = get_llm(temperature=0.7)
    res = await llm.ainvoke(messages)
    
    actions = ["Deep Breathing", "Quick Check-in"]
    if is_crisis:
        actions = ["Tap Panic Button", "Call 988 Crisis Line", "Grounding Exercise"]

    return {
        "messages": [res],
        "suggested_actions": actions,
    }


def build_companion_graph():
    workflow = StateGraph(CompanionState)

    workflow.add_node("evaluate_crisis", evaluate_crisis_node)
    workflow.add_node("generate_response", generate_response_node)

    workflow.add_edge(START, "evaluate_crisis")
    workflow.add_edge("evaluate_crisis", "generate_response")
    workflow.add_edge("generate_response", END)

    return workflow.compile()


# Graph instance
companion_app = build_companion_graph()
