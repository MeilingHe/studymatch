
from pgvector.sqlalchemy import VECTOR

from sqlalchemy import (
    Column,
    Date,
    Integer,
    MetaData,
    Table,
    Text,
    delete,
    insert,
    select,
)
from sqlalchemy.engine import Connection

from studymatch.ai.documents import Chunk
from studymatch.ai.embeddings import (
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSIONS,
    validate_vector,
)


metadata = MetaData()

knowledge_chunks = Table(
    "knowledge_chunks",
    metadata,

    Column("chunk_id", Text, primary_key=True),
    Column("document_id", Text, nullable=False),
    Column("program_id", Integer, nullable=False),
    Column("university", Text, nullable=False),
    Column("program_name", Text, nullable=False),
    Column("document_type", Text, nullable=False),
    Column("title", Text, nullable=False),
    Column("source_url", Text, nullable=False),
    Column("last_checked", Date, nullable=False),
    Column("language", Text, nullable=False),
    Column("chunk_index", Integer, nullable=False),
    Column("token_count", Integer, nullable=False),
    Column("text", Text, nullable=False),
    Column("embedding_model", Text, nullable=False),

    Column(
        "embedding",
        VECTOR(EMBEDDING_DIMENSIONS),
        nullable=False,
    ),
)


def replace_knowledge(
    conn: Connection,
    chunks: list[Chunk],
    embeddings: list[list[float]],
) -> int:
    """Replace the stored knowledge base with a new snapshot.

    The caller must manage the database transaction.
    """

    if not chunks:
        raise ValueError(
            "Cannot replace knowledge with an empty dataset."
        )

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    chunk_ids = [chunk.chunk_id for chunk in chunks]

    if len(set(chunk_ids)) != len(chunk_ids):
        raise ValueError("Duplicate chunk IDs.")

    rows = []

    for chunk, embedding in zip(
        chunks,
        embeddings,
        strict=True,
    ):
        validate_vector(embedding)

        row = chunk.model_dump()

        # Convert Pydantic URL into a regular string.
        row["source_url"] = str(chunk.source_url)

        row["embedding_model"] = EMBEDDING_MODEL
        row["embedding"] = embedding

        rows.append(row)

    # Replace only the derived knowledge table.
    # Universities and programs remain unchanged.
    conn.execute(delete(knowledge_chunks))

    conn.execute(
        insert(knowledge_chunks),
        rows,
    )

    return len(rows)


def search_chunks(
    conn: Connection,
    query_embedding: list[float],
    top_k: int = 5,
    program_id: int | None = None,
) -> list[dict]:
    """Retrieve the nearest knowledge chunks."""

    validate_vector(query_embedding)

    if not 1 <= top_k <= 20:
        raise ValueError(
            "top_k must be between 1 and 20."
        )

    distance = knowledge_chunks.c.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(
            knowledge_chunks.c.chunk_id,
            knowledge_chunks.c.program_id,
            knowledge_chunks.c.university,
            knowledge_chunks.c.program_name,
            knowledge_chunks.c.document_type,
            knowledge_chunks.c.title,
            knowledge_chunks.c.source_url,
            knowledge_chunks.c.last_checked,
            knowledge_chunks.c.text,
            distance.label("distance"),
        )
        .where(
            knowledge_chunks.c.embedding_model
            == EMBEDDING_MODEL
        )
    )

    if program_id is not None:
        statement = statement.where(
            knowledge_chunks.c.program_id == program_id
        )

    statement = (
        statement
        .order_by(
            distance.asc(),
            knowledge_chunks.c.chunk_id.asc(),
        )
        .limit(top_k)
    )

    rows = conn.execute(statement).mappings().all()

    return [
        {
            **dict(row),
            "similarity": 1.0 - float(row["distance"]),
        }
        for row in rows
    ]
