
import logging
from datetime import date

from pydantic import BaseModel, HttpUrl
from sqlalchemy.engine import Engine

from studymatch.ai.embeddings import EmbeddingClient
from studymatch.ai.vector_store import search_chunks


logger = logging.getLogger(__name__)

DEFAULT_TOP_K = 5
DEFAULT_MIN_SIMILARITY = 0.30
MAX_QUESTION_LENGTH = 2000


class RetrievedChunk(BaseModel):
    """Validated result returned by semantic search."""

    chunk_id: str
    program_id: int
    university: str
    program_name: str
    document_type: str
    title: str
    source_url: HttpUrl
    last_checked: date
    text: str
    similarity: float


def normalize_question(question: str) -> str:
    """Validate and normalize a user question."""

    question = question.strip()

    if not question:
        raise ValueError("Question must not be empty.")

    if len(question) > MAX_QUESTION_LENGTH:
        raise ValueError("Question is too long.")

    return question


class Retriever:
    """Retrieve relevant StudyMatch knowledge chunks."""

    def __init__(
        self,
        engine: Engine,
        embedding_client: EmbeddingClient | None = None,
    ):
        self.engine = engine
        self.embedding_client = embedding_client

    def retrieve(
        self,
        question: str,
        top_k: int = DEFAULT_TOP_K,
        program_id: int | None = None,
        min_similarity: float = DEFAULT_MIN_SIMILARITY,
    ) -> list[RetrievedChunk]:

        question = normalize_question(question)

        if not 1 <= top_k <= 20:
            raise ValueError(
                "top_k must be between 1 and 20."
            )

        if not -1.0 <= min_similarity <= 1.0:
            raise ValueError(
                "min_similarity must be between -1 and 1."
            )

        if program_id is not None and program_id <= 0:
            raise ValueError(
                "Program ID must be positive."
            )

        client = (
            self.embedding_client
            if self.embedding_client is not None
            else EmbeddingClient()
        )

        query_embedding = client.embed_text(question)

        with self.engine.connect() as conn:
            results = search_chunks(
                conn,
                query_embedding,
                top_k=top_k,
                program_id=program_id,
            )

        chunks = [
            RetrievedChunk.model_validate(result)
            for result in results
        ]

        relevant_chunks = [
            chunk
            for chunk in chunks
            if chunk.similarity >= min_similarity
        ]

        logger.info(
            "Retrieved %d chunks; retained %d relevant chunks.",
            len(chunks),
            len(relevant_chunks),
        )

        return relevant_chunks
