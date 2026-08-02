"""
Pinecone vector store integration.

Provides document storage and semantic search using Pinecone.
Supports multiple namespaces for different document types
(resumes, knowledge base, etc.).

Usage:
    from app.ai.rag.vector_store import PineconeStore
    
    store = PineconeStore()
    await store.upsert_documents("resumes", docs, metadata)
    results = await store.search("resumes", query, top_k=10)
"""

import logging
from typing import Any, Optional
import asyncio

from pinecone import Pinecone

from app.core.config import get_settings
from app.ai.embeddings.service import embed_text, embed_batch

logger = logging.getLogger(__name__)

# Module-level Pinecone client
_pinecone_client: Optional[Pinecone] = None
_index = None


def init_pinecone() -> None:
    """
    Initialize the Pinecone client and index.

    Called during application startup.
    """
    global _pinecone_client, _index
    settings = get_settings()

    if not settings.PINECONE_API_KEY:
        logger.warning("PINECONE_API_KEY not set — vector store disabled")
        return

    _pinecone_client = Pinecone(api_key=settings.PINECONE_API_KEY)
    _index = _pinecone_client.Index(settings.PINECONE_INDEX_NAME)
    logger.info("Pinecone initialized — index: %s", settings.PINECONE_INDEX_NAME)


def get_index():
    """Get the active Pinecone index."""
    if _index is None:
        logger.warning("Pinecone index not initialized — operations will be skipped")
    return _index


class PineconeStore:
    """
    High-level interface to Pinecone vector store.

    Supports multiple namespaces for organizing different
    document types (e.g., 'resumes', 'knowledge-base').
    """

    def __init__(self):
        self.index = get_index()

    async def upsert_documents(
        self,
        namespace: str,
        ids: list[str],
        texts: list[str],
        metadata: Optional[list[dict[str, Any]]] = None,
    ) -> int:
        """
        Embed and upsert documents into Pinecone.

        Args:
            namespace: Pinecone namespace (e.g., "resumes").
            ids: Unique IDs for each document.
            texts: Document texts to embed.
            metadata: Optional metadata dicts for each document.

        Returns:
            Number of vectors upserted.
        """
        if self.index is None:
            logger.warning("Pinecone not available — skipping upsert")
            return 0

        # Generate embeddings
        vectors = await embed_batch(texts)

        # Build upsert records
        records = []
        for i, (doc_id, vector) in enumerate(zip(ids, vectors)):
            record = {
                "id": doc_id,
                "values": vector,
                "metadata": {
                    "text": texts[i][:1000],  # Truncate for metadata limits
                    **(metadata[i] if metadata and i < len(metadata) else {}),
                },
            }
            records.append(record)

        # Upsert in batches of 100
        batch_size = 100
        total_upserted = 0
        for i in range(0, len(records), batch_size):
            batch = records[i : i + batch_size]
            await asyncio.to_thread(
                self.index.upsert, vectors=batch, namespace=namespace
            )
            total_upserted += len(batch)

        logger.info(
            "Upserted %d vectors to Pinecone namespace '%s'",
            total_upserted,
            namespace,
        )
        return total_upserted

    async def search(
        self,
        namespace: str,
        query: str,
        top_k: int = 10,
        filter: Optional[dict] = None,
    ) -> list[dict[str, Any]]:
        """
        Semantic search using Pinecone.

        Args:
            namespace: Pinecone namespace to search.
            query: Natural language search query.
            top_k: Number of results to return.
            filter: Optional metadata filter.

        Returns:
            List of results with id, score, and metadata.
        """
        if self.index is None:
            logger.warning("Pinecone not available — returning empty results")
            return []

        # Embed the query
        query_vector = await embed_text(query)

        # Search Pinecone
        results = await asyncio.to_thread(
            self.index.query,
            vector=query_vector,
            top_k=top_k,
            namespace=namespace,
            include_metadata=True,
            filter=filter,
        )

        # Format results
        matches = []
        for match in results.get("matches", []):
            matches.append(
                {
                    "id": match["id"],
                    "score": match["score"],
                    "metadata": match.get("metadata", {}),
                }
            )

        logger.info(
            "Pinecone search in '%s' returned %d results for query: %s",
            namespace,
            len(matches),
            query[:100],
        )
        return matches

    async def delete(
        self,
        namespace: str,
        ids: Optional[list[str]] = None,
        delete_all: bool = False,
    ) -> None:
        """
        Delete vectors from Pinecone.

        Args:
            namespace: Pinecone namespace.
            ids: Specific vector IDs to delete.
            delete_all: If True, delete all vectors in the namespace.
        """
        if self.index is None:
            return

        if delete_all:
            await asyncio.to_thread(
                self.index.delete, delete_all=True, namespace=namespace
            )
            logger.info("Deleted all vectors in namespace '%s'", namespace)
        elif ids:
            await asyncio.to_thread(
                self.index.delete, ids=ids, namespace=namespace
            )
            logger.info("Deleted %d vectors from namespace '%s'", len(ids), namespace)
