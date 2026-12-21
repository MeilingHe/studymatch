import os
from pathlib import Path
from unittest.mock import Mock

import pytest
from dotenv import dotenv_values
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

from studymatch.ai.documents import Chunk
from studymatch.ai.embeddings import EMBEDDING_DIMENSIONS
from studymatch.ai.vector_store import (
    replace_knowledge,
    search_chunks,
)


def test_reject_empty_knowledge():
    conn = Mock()

    with pytest.raises(ValueError):
        replace_knowledge(conn, [], [])

    conn.execute.assert_not_called()


def test_reject_mismatched_counts():
    conn = Mock()

    with pytest.raises(ValueError):
        replace_knowledge(conn, [Mock()], [])

    conn.execute.assert_not_called()


@pytest.fixture
def vector_connection():
    project_root = Path(__file__).resolve().parents[2]

    env_path = project_root / "src" / "studymatch" / ".env"

    file_config = dotenv_values(env_path)

    database_url = (
        os.getenv("TEST_VECTOR_DATABASE_URL")
        or file_config.get("TEST_VECTOR_DATABASE_URL")
    )

    if not database_url:
        pytest.skip(
            "Vector test database is not configured."
        )

    url = make_url(database_url)

    if url.database != "studymatch_vector_test":
        pytest.fail(
            "Refusing to run against a non-test database."
        )

    engine = create_engine(database_url)

    try:
        with engine.connect() as conn:
            transaction = conn.begin()

            try:
                current_database = conn.execute(
                    text("SELECT current_database()")
                ).scalar_one()

                if current_database != "studymatch_vector_test":
                    pytest.fail(
                        "Connected to an incorrect test database."
                    )

                yield conn
            finally:
                transaction.rollback()
    finally:
        engine.dispose()


def make_chunk(
    program_id: int,
    chunk_id: str,
    content: str,
    index: int,
) -> Chunk:
    return Chunk(
        document_id="test-document",
        program_id=program_id,
        university="Test University",
        program_name="Computer Science",
        document_type="admission",
        title="Test admission information",
        source_url="https://example.com/test",
        last_checked="2026-12-20",
        language="en",
        chunk_id=chunk_id,
        chunk_index=index,
        token_count=4,
        text=content,
    )


def test_store_and_search_vectors(
    vector_connection,
):
    conn = vector_connection

    program_id = conn.execute(
        text(
            "SELECT id FROM programs "
            "ORDER BY id LIMIT 1"
        )
    ).scalar_one()

    chunks = [
        make_chunk(
            program_id,
            "test-document-000",
            "Academic admission requirements",
            0,
        ),
        make_chunk(
            program_id,
            "test-document-001",
            "Program duration information",
            1,
        ),
    ]

    first_vector = (
        [1.0]
        + [0.0] * (EMBEDDING_DIMENSIONS - 1)
    )

    second_vector = (
        [0.0, 1.0]
        + [0.0] * (EMBEDDING_DIMENSIONS - 2)
    )

    stored = replace_knowledge(
        conn,
        chunks,
        [first_vector, second_vector],
    )

    assert stored == 2

    results = search_chunks(
        conn,
        first_vector,
        top_k=2,
    )

    assert len(results) == 2

    assert (
        results[0]["chunk_id"]
        == "test-document-000"
    )

    assert results[0]["similarity"] == pytest.approx(1.0)
    assert results[1]["similarity"] == pytest.approx(0.0)

    assert results[0]["source_url"] == (
        "https://example.com/test"
    )

    # Verify Top-K.
    limited = search_chunks(
        conn,
        first_vector,
        top_k=1,
    )

    assert len(limited) == 1

    # Verify program filtering.
    filtered = search_chunks(
        conn,
        first_vector,
        program_id=program_id,
    )

    assert len(filtered) == 2

    missing = search_chunks(
        conn,
        first_vector,
        program_id=-1,
    )

    assert missing == []

    # Verify repeated ingestion does not create duplicates.
    replace_knowledge(
        conn,
        chunks,
        [first_vector, second_vector],
    )

    count = conn.execute(
        text("SELECT COUNT(*) FROM knowledge_chunks")
    ).scalar_one()

    assert count == 2
