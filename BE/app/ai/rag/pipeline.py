"""
RAG (Retrieval-Augmented Generation) pipeline.

Provides document ingestion (chunking + embedding + storage)
and retrieval-augmented generation for grounded LLM responses.

Usage:
    from app.ai.rag.pipeline import RAGPipeline
    
    rag = RAGPipeline()
    await rag.ingest("knowledge-base", doc_id, text, metadata)
    answer = await rag.query("knowledge-base", "What is the leave policy?")
"""

import logging
from typing import Any, Optional

try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:
    from langchain.text_splitter import RecursiveCharacterTextSplitter

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.ai.providers.openai_provider import get_llm
from app.ai.rag.vector_store import PineconeStore

logger = logging.getLogger(__name__)

# Default RAG system prompt
DEFAULT_RAG_SYSTEM_PROMPT = """You are a helpful assistant that answers questions based on the provided context.

RULES:
1. Answer ONLY based on the provided context. Do not use outside knowledge.
2. If the context doesn't contain enough information to answer, say so clearly.
3. Cite relevant parts of the context to support your answer.
4. Be concise but thorough.

CONTEXT:
{context}
"""


class RAGPipeline:
    """
    End-to-end RAG pipeline for document ingestion and retrieval.
    """

    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        top_k: int = 5,
    ):
        """
        Initialize the RAG pipeline.

        Args:
            chunk_size: Maximum characters per text chunk.
            chunk_overlap: Overlap between adjacent chunks.
            top_k: Number of chunks to retrieve for context.
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.top_k = top_k
        self.store = PineconeStore()
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    async def ingest(
        self,
        namespace: str,
        doc_id: str,
        text: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> int:
        """
        Ingest a document: chunk → embed → store in Pinecone.

        Args:
            namespace: Pinecone namespace (e.g., "knowledge-base").
            doc_id: Base document ID.
            text: Full document text.
            metadata: Additional metadata for all chunks.

        Returns:
            Number of chunks stored.
        """
        # Split text into chunks
        chunks = self.splitter.split_text(text)
        if not chunks:
            logger.warning("No chunks produced for document %s", doc_id)
            return 0

        # Generate unique IDs for each chunk
        chunk_ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]

        # Build metadata for each chunk
        chunk_metadata = []
        for i, chunk in enumerate(chunks):
            meta = {
                "doc_id": doc_id,
                "chunk_index": i,
                "total_chunks": len(chunks),
                **(metadata or {}),
            }
            chunk_metadata.append(meta)

        # Store in Pinecone
        count = await self.store.upsert_documents(
            namespace=namespace,
            ids=chunk_ids,
            texts=chunks,
            metadata=chunk_metadata,
        )

        logger.info(
            "Ingested document %s: %d chunks into namespace '%s'",
            doc_id,
            count,
            namespace,
        )
        return count

    async def retrieve(
        self,
        namespace: str,
        query: str,
        top_k: Optional[int] = None,
        filter: Optional[dict] = None,
    ) -> list[dict[str, Any]]:
        """
        Retrieve relevant chunks for a query.

        Args:
            namespace: Pinecone namespace to search.
            query: User's question or search query.
            top_k: Number of chunks to retrieve (overrides default).
            filter: Optional metadata filter.

        Returns:
            List of relevant chunks with scores and metadata.
        """
        return await self.store.search(
            namespace=namespace,
            query=query,
            top_k=top_k or self.top_k,
            filter=filter,
        )

    async def query(
        self,
        namespace: str,
        question: str,
        system_prompt: Optional[str] = None,
        top_k: Optional[int] = None,
        filter: Optional[dict] = None,
    ) -> dict[str, Any]:
        """
        Full RAG query: retrieve context → generate answer.

        Args:
            namespace: Pinecone namespace.
            question: User's question.
            system_prompt: Custom system prompt (uses default if None).
            top_k: Number of chunks to retrieve.
            filter: Optional metadata filter.

        Returns:
            Dict with 'answer', 'sources', and 'context' used.
        """
        # Step 1: Retrieve relevant chunks
        results = await self.retrieve(
            namespace=namespace,
            query=question,
            top_k=top_k,
            filter=filter,
        )

        # Build context from retrieved chunks
        context_parts = []
        sources = []
        for r in results:
            text = r.get("metadata", {}).get("text", "")
            if text:
                context_parts.append(text)
                sources.append(
                    {
                        "doc_id": r.get("metadata", {}).get("doc_id", ""),
                        "chunk": text[:200],
                        "score": r.get("score", 0.0),
                    }
                )

        context = "\n\n---\n\n".join(context_parts) if context_parts else "No relevant context found."

        # Step 2: Generate answer with LLM
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_prompt or DEFAULT_RAG_SYSTEM_PROMPT),
                ("human", "{question}"),
            ]
        )

        llm = get_llm(temperature=0.3)
        chain = prompt | llm | StrOutputParser()

        answer = await chain.ainvoke(
            {"context": context, "question": question}
        )

        return {
            "answer": answer,
            "sources": sources,
            "chunks_used": len(context_parts),
        }

    async def delete_document(self, namespace: str, doc_id: str) -> None:
        """
        Delete all chunks for a document from the vector store.

        Args:
            namespace: Pinecone namespace.
            doc_id: Document ID whose chunks to delete.
        """
        # Note: Pinecone doesn't support metadata-based deletion in all tiers.
        # For production, maintain a chunk ID mapping in MongoDB.
        logger.info("Deleting document %s from namespace '%s'", doc_id, namespace)
        # This is a best-effort approach — assumes chunk IDs follow the convention
        # For a complete solution, store chunk IDs in MongoDB
        await self.store.delete(namespace=namespace, ids=[f"{doc_id}_chunk_{i}" for i in range(100)])
