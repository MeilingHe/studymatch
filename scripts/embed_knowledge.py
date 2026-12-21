import argparse
from pathlib import Path

from sqlalchemy import select, text

from studymatch.ai.documents import Chunk
from studymatch.ai.embeddings import (
    DEFAULT_BATCH_SIZE,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSIONS,
    EmbeddingClient,
    build_embedding_text,
)
from studymatch.ai.vector_store import (
    knowledge_chunks,
    replace_knowledge,
)
from studymatch.db.database import engine


def load_chunks(path: Path) -> list[Chunk]:
    """Load prepared knowledge chunks from JSONL."""

    chunks = []

    with path.open(encoding="utf-8") as file:
        for line in file:
            if line.strip():
                chunks.append(
                    Chunk.model_validate_json(line)
                )

    if not chunks:
        raise ValueError("No knowledge chunks found.")

    chunk_ids = [chunk.chunk_id for chunk in chunks]

    if len(set(chunk_ids)) != len(chunk_ids):
        raise ValueError("Duplicate chunk IDs.")

    return chunks


def verify_database(chunks: list[Chunk]) -> None:
    """Verify schema availability and referenced programs."""

    with engine.connect() as conn:
        # Confirm knowledge table exists.
        conn.execute(
            select(knowledge_chunks.c.chunk_id).limit(1)
        )

        existing_program_ids = set(
            conn.execute(
                text("SELECT id FROM programs")
            ).scalars().all()
        )

    referenced_program_ids = {
        chunk.program_id for chunk in chunks
    }

    missing_ids = (
        referenced_program_ids - existing_program_ids
    )

    if missing_ids:
        raise ValueError(
            f"Unknown program IDs: {sorted(missing_ids)}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate and store knowledge embeddings."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/knowledge/chunks.jsonl"),
    )

    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
    )

    args = parser.parse_args()

    if not 1 <= args.batch_size <= 128:
        parser.error(
            "Batch size must be between 1 and 128."
        )

    chunks = load_chunks(args.input)

    # Fail before paid API calls if the schema or IDs are wrong.
    verify_database(chunks)

    print(f"Loaded chunks: {len(chunks)}")
    print(f"Embedding model: {EMBEDDING_MODEL}")
    print(f"Vector dimensions: {EMBEDDING_DIMENSIONS}")
    print(f"Batch size: {args.batch_size}")

    client = EmbeddingClient()

    embeddings = []

    for start in range(
        0,
        len(chunks),
        args.batch_size,
    ):
        batch = chunks[start:start + args.batch_size]

        texts = [
            build_embedding_text(chunk)
            for chunk in batch
        ]

        batch_embeddings = client.embed_texts(texts)

        embeddings.extend(batch_embeddings)

        print(
            f"Embedded {len(embeddings)}/{len(chunks)} chunks"
        )

    # Do not modify the database until all embeddings exist.
    # engine.begin() commits on success and rolls back on error.
    with engine.begin() as conn:
        stored_count = replace_knowledge(
            conn,
            chunks,
            embeddings,
        )

    print("\nEmbedding ingestion completed.")
    print(f"Stored chunks: {stored_count}")
    print(f"Model: {EMBEDDING_MODEL}")


if __name__ == "__main__":
    main()
