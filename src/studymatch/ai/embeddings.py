import logging
import math

from openai import OpenAI, APIError

from studymatch.ai.config import get_ai_config
from studymatch.ai.documents import Chunk


logger = logging.getLogger(__name__)

EMBEDDING_MODEL = "text-embedding-3-small"
EMBEDDING_DIMENSIONS = 1536
DEFAULT_BATCH_SIZE = 32


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


def validate_vector(vector: list[float]) -> None:
    """Validate embedding dimensions and numerical values."""

    if len(vector) != EMBEDDING_DIMENSIONS:
        raise ValueError(
            f"Expected {EMBEDDING_DIMENSIONS} dimensions, "
            f"received {len(vector)}."
        )

    if not all(math.isfinite(value) for value in vector):
        raise ValueError(
            "Embedding contains non-finite values."
        )

    if not any(value != 0 for value in vector):
        raise ValueError(
            "Embedding must not be a zero vector."
        )


def build_embedding_text(chunk: Chunk) -> str:
    """Add relevant program context to a knowledge chunk."""

    return (
        f"University: {chunk.university}\n"
        f"Program: {chunk.program_name}\n"
        f"Category: {chunk.document_type}\n"
        f"Title: {chunk.title}\n\n"
        f"{chunk.text}"
    )


class EmbeddingClient:
    """Client for OpenAI embedding generation."""

    def __init__(
        self,
        client: OpenAI | None = None,
    ):
        if client is not None:
            self.client = client
        else:
            config = get_ai_config()

            self.client = OpenAI(
                api_key=config.api_key,
                timeout=config.timeout,
                max_retries=config.max_retries,
            )

    def embed_texts(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Generate embeddings for multiple texts."""

        if not texts:
            return []

        if any(not text.strip() for text in texts):
            raise ValueError(
                "Embedding input must not be empty."
            )

        try:
            logger.info(
                "Generating embeddings for %d texts",
                len(texts),
            )

            response = self.client.embeddings.create(
                model=EMBEDDING_MODEL,
                input=texts,
                dimensions=EMBEDDING_DIMENSIONS,
                encoding_format="float",
            )

        except APIError as exc:
            logger.error("Embedding API request failed.")

            raise EmbeddingError(
                "Failed to generate embeddings."
            ) from exc

        # Preserve the relationship between input and output.
        items = sorted(
            response.data,
            key=lambda item: item.index,
        )

        expected_indexes = list(range(len(texts)))
        actual_indexes = [item.index for item in items]

        if actual_indexes != expected_indexes:
            raise EmbeddingError(
                "Unexpected embedding response indexes."
            )

        vectors = [item.embedding for item in items]

        for vector in vectors:
            try:
                validate_vector(vector)
            except ValueError as exc:
                raise EmbeddingError(
                    "Received an invalid embedding."
                ) from exc

        return vectors

    def embed_text(self, text: str) -> list[float]:
        """Generate one embedding."""

        return self.embed_texts([text])[0]
