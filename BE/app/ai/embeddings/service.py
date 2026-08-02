"""
OpenAI embeddings service.

Provides text embedding generation using OpenAI's embedding models
for semantic search and RAG operations.

Usage:
    from app.ai.embeddings.service import get_embeddings, embed_text, embed_batch
"""

import logging
from typing import Optional

from langchain_openai import OpenAIEmbeddings

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Module-level singleton
_embeddings: Optional[OpenAIEmbeddings] = None


def get_embeddings() -> OpenAIEmbeddings:
    """
    Get the singleton OpenAI embeddings instance.

    Returns:
        Configured OpenAIEmbeddings instance.
    """
    global _embeddings
    if _embeddings is None:
        settings = get_settings()
        _embeddings = OpenAIEmbeddings(
            model=settings.OPENAI_EMBEDDING_MODEL,
            api_key=settings.OPENAI_API_KEY,
        )
        logger.info("OpenAI embeddings initialized — model: %s", settings.OPENAI_EMBEDDING_MODEL)
    return _embeddings


async def embed_text(text: str) -> list[float]:
    """
    Generate an embedding vector for a single text.

    Args:
        text: The text to embed.

    Returns:
        List of floats representing the embedding vector.
    """
    embeddings = get_embeddings()
    return await embeddings.aembed_query(text)


async def embed_batch(texts: list[str]) -> list[list[float]]:
    """
    Generate embedding vectors for multiple texts.

    Args:
        texts: List of texts to embed.

    Returns:
        List of embedding vectors.
    """
    embeddings = get_embeddings()
    return await embeddings.aembed_documents(texts)
