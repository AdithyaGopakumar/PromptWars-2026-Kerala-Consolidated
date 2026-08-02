"""
OpenAI LLM provider using LangChain.

Provides factory functions for creating LLM instances
with consistent configuration across the application.

Usage:
    from app.ai.providers.openai_provider import get_llm, get_structured_llm
    
    llm = get_llm()
    response = await llm.ainvoke("Hello!")
"""

import logging
from typing import Any, Optional, Type

from langchain_openai import ChatOpenAI
from pydantic import BaseModel

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def get_llm(
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None,
    **kwargs: Any,
) -> ChatOpenAI:
    """
    Create a ChatOpenAI LLM instance.

    Args:
        model: Model name (defaults to settings.OPENAI_MODEL).
        temperature: Sampling temperature (0.0 = deterministic, 1.0 = creative).
        max_tokens: Maximum tokens in response.
        **kwargs: Additional ChatOpenAI parameters.

    Returns:
        Configured ChatOpenAI instance.
    """
    settings = get_settings()
    return ChatOpenAI(
        model=model or settings.OPENAI_MODEL,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=settings.OPENAI_API_KEY,
        **kwargs,
    )


def get_structured_llm(
    output_schema: Type[BaseModel],
    model: Optional[str] = None,
    temperature: float = 0.3,
    **kwargs: Any,
) -> Any:
    """
    Create an LLM that returns structured Pydantic output.

    Uses LangChain's `with_structured_output()` for reliable JSON parsing.

    Args:
        output_schema: Pydantic model class defining the expected output shape.
        model: Model name (defaults to settings.OPENAI_MODEL).
        temperature: Lower temperature for structured output reliability.
        **kwargs: Additional ChatOpenAI parameters.

    Returns:
        LLM chain that outputs instances of `output_schema`.
    """
    llm = get_llm(model=model, temperature=temperature, **kwargs)
    return llm.with_structured_output(output_schema)


def get_json_llm(
    model: Optional[str] = None,
    temperature: float = 0.3,
    **kwargs: Any,
) -> ChatOpenAI:
    """
    Create an LLM configured for JSON output mode.

    Args:
        model: Model name.
        temperature: Sampling temperature.
        **kwargs: Additional parameters.

    Returns:
        ChatOpenAI with response_format={"type": "json_object"}.
    """
    settings = get_settings()
    return ChatOpenAI(
        model=model or settings.OPENAI_MODEL,
        temperature=temperature,
        api_key=settings.OPENAI_API_KEY,
        model_kwargs={"response_format": {"type": "json_object"}},
        **kwargs,
    )
