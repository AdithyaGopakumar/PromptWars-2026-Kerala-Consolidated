"""
Education service — RAG-based educational QA and resource management.
"""

import logging
import os
from typing import Any

import aiofiles
from app.ai.rag.pipeline import RAGPipeline
from app.ai.prompts.education_prompts import EDUCATION_RAG_SYSTEM_PROMPT
from app.core.config import get_settings

logger = logging.getLogger(__name__)

KNOWLEDGE_NAMESPACE = "education-knowledge"
rag_pipeline = RAGPipeline()

DEFAULT_TOPICS = [
    {"id": "harm-reduction", "title": "Harm Reduction Principles", "description": "Overdose prevention, Narcan/Naloxone usage, safety strategies."},
    {"id": "coping-triggers", "title": "Managing Cravings & Triggers", "description": "Cognitive behavioral techniques, grounding, HALT principle."},
    {"id": "withdrawal-detox", "title": "Understanding Withdrawal & Detox", "description": "Medical detox guidance, safe symptoms management, MAT info."},
    {"id": "caregiver-guide", "title": "Caregiver & Family Support", "description": "Setting boundaries, supportive communication, avoiding enabling."},
    {"id": "mental-health", "title": "Co-occurring Mental Health", "description": "Dual diagnosis, anxiety, depression, and trauma-informed recovery."},
]


async def ask_question(question: str) -> dict:
    res = await rag_pipeline.query(
        namespace=KNOWLEDGE_NAMESPACE,
        question=question,
        system_prompt=EDUCATION_RAG_SYSTEM_PROMPT,
    )
    return res


async def upload_resource(file) -> dict:
    settings = get_settings()
    file_path = os.path.join(settings.UPLOAD_DIR, "knowledge", file.filename)

    async with aiofiles.open(file_path, "wb") as f:
        content = await file.read()
        await f.write(content)

    # Read text for RAG ingestion
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        chunk_count = await rag_pipeline.ingest(
            namespace=KNOWLEDGE_NAMESPACE,
            doc_id=file.filename,
            text=text,
            metadata={"source": file.filename},
        )
    except Exception as e:
        logger.error("RAG ingestion error for %s: %s", file.filename, e)
        chunk_count = 0

    return {
        "filename": file.filename,
        "chunks_indexed": chunk_count,
        "status": "success",
    }


def get_topics() -> list[dict]:
    return DEFAULT_TOPICS
