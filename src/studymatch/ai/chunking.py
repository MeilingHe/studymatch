
import tiktoken

from studymatch.ai.documents import Chunk, Document


DEFAULT_CHUNK_SIZE = 500
DEFAULT_CHUNK_OVERLAP = 50
TOKENIZER_NAME = "cl100k_base"


def count_tokens(text: str) -> int:
    """Count tokens using the embedding model's tokenizer."""

    encoding = tiktoken.get_encoding(TOKENIZER_NAME)

    return len(
        encoding.encode(text, disallowed_special=())
    )


def clean_text(text: str) -> str:
    """Normalize whitespace and remove empty lines."""

    return " ".join(text.split())


def chunk_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[str]:
    """Split text into overlapping, token-budgeted chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if not 0 <= overlap < chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller "
            "than the chunk size."
        )

    words = clean_text(text).split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        end = start

        # Add complete words while respecting the token budget.
        while end < len(words):
            candidate = " ".join(words[start:end + 1])

            if count_tokens(candidate) > chunk_size:
                break

            end += 1

        if end == start:
            raise ValueError(
                "A single word exceeds the chunk token budget."
            )

        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        if end == len(words):
            break

        # Retain up to 'overlap' tokens from the previous chunk.
        next_start = end

        while next_start > start + 1:
            candidate = " ".join(
                words[next_start - 1:end]
            )

            if count_tokens(candidate) > overlap:
                break

            next_start -= 1

        start = next_start

    return chunks


def chunk_document(
    document: Document,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Chunk]:
    """Convert a document into chunks with source metadata."""

    texts = chunk_text(
        document.text,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    metadata = document.model_dump(exclude={"text"})

    return [
        Chunk(
            **metadata,
            chunk_id=f"{document.document_id}-{index:03d}",
            chunk_index=index,
            token_count=count_tokens(text),
            text=text,
        )
        for index, text in enumerate(texts)
    ]


def chunk_documents(
    documents: list[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Chunk]:
    """Convert multiple documents into chunks."""

    return [
        chunk
        for document in documents
        for chunk in chunk_document(
            document,
            chunk_size=chunk_size,
            overlap=overlap,
        )
    ]
