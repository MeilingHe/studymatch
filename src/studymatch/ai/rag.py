
import json
import logging
import re
from datetime import date
from typing import Literal

from pydantic import BaseModel, HttpUrl

from studymatch.ai.llm_client import LLMClient
from studymatch.ai.prompts import RAG_SYSTEM_PROMPT
from studymatch.ai.retriever import (
    DEFAULT_TOP_K,
    DEFAULT_MIN_SIMILARITY,
    RetrievedChunk,
    Retriever,
    normalize_question,
)


logger = logging.getLogger(__name__)

MAX_CONTEXT_CHARS = 16000

INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"

FALLBACK_ANSWER = (
    "The available StudyMatch knowledge base does not "
    "contain enough information to answer this "
    "question reliably."
)


class RAGError(Exception):
    """Raised when a generated answer is invalid."""


class SourceReference(BaseModel):
    """A source cited in a generated answer."""

    source_id: str
    chunk_id: str
    program_id: int
    university: str
    program_name: str
    title: str
    source_url: HttpUrl
    last_checked: date
    similarity: float


class RAGResult(BaseModel):
    """Structured result of RAG answer generation."""

    status: Literal[
        "answered",
        "insufficient_evidence",
    ]

    answer: str
    sources: list[SourceReference]
    retrieved_count: int


def build_context(
    chunks: list[RetrievedChunk],
) -> tuple[list[dict], dict[str, SourceReference]]:
    """Construct bounded context and source mappings."""

    context = []
    source_map = {}

    for chunk in chunks:
        source_id = f"S{len(context) + 1}"

        entry = {
            "source_id": source_id,
            "university": chunk.university,
            "program_name": chunk.program_name,
            "program_id": chunk.program_id,
            "document_type": chunk.document_type,
            "title": chunk.title,
            "last_checked": chunk.last_checked.isoformat(),
            "text": chunk.text,
        }

        candidate_context = context + [entry]

        serialized = json.dumps(
            candidate_context,
            ensure_ascii=False,
        )

        if len(serialized) > MAX_CONTEXT_CHARS:
            continue

        context.append(entry)

        source_map[source_id] = SourceReference(
            source_id=source_id,
            chunk_id=chunk.chunk_id,
            program_id=chunk.program_id,
            university=chunk.university,
            program_name=chunk.program_name,
            title=chunk.title,
            source_url=chunk.source_url,
            last_checked=chunk.last_checked,
            similarity=chunk.similarity,
        )

    return context, source_map


def insufficient_evidence(
    retrieved_count: int,
) -> RAGResult:
    """Return a consistent insufficient-evidence result."""

    return RAGResult(
        status="insufficient_evidence",
        answer=FALLBACK_ANSWER,
        sources=[],
        retrieved_count=retrieved_count,
    )


def resolve_citations(
    answer: str,
    source_map: dict[str, SourceReference],
) -> list[SourceReference]:
    """Resolve and validate citations in an LLM answer."""

    citation_ids = re.findall(
        r"\[(S[^\]\n]*)\]",
        answer,
        flags=re.IGNORECASE,
    )

    if not citation_ids:
        raise RAGError(
            "Generated answer does not contain citations."
        )

    # Remove duplicates while preserving citation order.
    unique_ids = list(dict.fromkeys(citation_ids))

    invalid_ids = [
        source_id
        for source_id in unique_ids
        if source_id not in source_map
    ]

    if invalid_ids:
        raise RAGError(
            "Generated answer contains invalid citations."
        )

    # URLs must come from the database, not the LLM.
    if re.search(
        r"https?://|www\.",
        answer,
        flags=re.IGNORECASE,
    ):
        raise RAGError(
            "Generated answer contains an unexpected URL."
        )

    return [
        source_map[source_id]
        for source_id in unique_ids
    ]


class RAGService:
    """Coordinate knowledge retrieval and answer generation."""

    def __init__(
        self,
        retriever: Retriever,
        llm_client: LLMClient | None = None,
    ):
        self.retriever = retriever
        self.llm_client = llm_client

    def answer(
        self,
        question: str,
        top_k: int = DEFAULT_TOP_K,
        program_id: int | None = None,
        min_similarity: float = DEFAULT_MIN_SIMILARITY,
    ) -> RAGResult:

        question = normalize_question(question)

        chunks = self.retriever.retrieve(
            question,
            top_k=top_k,
            program_id=program_id,
            min_similarity=min_similarity,
        )

        retrieved_count = len(chunks)

        if not chunks:
            logger.info("No relevant knowledge found.")

            return insufficient_evidence(
                retrieved_count
            )

        context, source_map = build_context(chunks)

        if not context:
            return insufficient_evidence(
                retrieved_count
            )

        client = (
            self.llm_client
            if self.llm_client is not None
            else LLMClient()
        )

        generated_answer = client.generate(
            question,
            system_prompt=RAG_SYSTEM_PROMPT,
            context=context,
        ).strip()

        if generated_answer == INSUFFICIENT_EVIDENCE:
            return insufficient_evidence(
                retrieved_count
            )

        cited_sources = resolve_citations(
            generated_answer,
            source_map,
        )

        logger.info(
            "RAG answer generated with %d cited sources.",
            len(cited_sources),
        )

        return RAGResult(
            status="answered",
            answer=generated_answer,
            sources=cited_sources,
            retrieved_count=retrieved_count,
        )
