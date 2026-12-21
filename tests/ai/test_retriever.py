
from unittest.mock import MagicMock, Mock

import pytest

from studymatch.ai.retriever import Retriever
from studymatch.ai.embeddings import EMBEDDING_DIMENSIONS


@pytest.fixture
def engine():
    return MagicMock()


@pytest.fixture
def embedding_client():
    client = Mock()

    client.embed_text.return_value = (
        [1.0]
        + [0.0] * (EMBEDDING_DIMENSIONS - 1)
    )

    return client


@pytest.fixture
def retriever(engine, embedding_client):
    return Retriever(
        engine=engine,
        embedding_client=embedding_client,
    )


def make_result(
    chunk_id: str,
    similarity: float,
    program_id: int = 1,
):
    return {
        "chunk_id": chunk_id,
        "program_id": program_id,
        "university": "Test University",
        "program_name": "Computer Science",
        "document_type": "admission",
        "title": "Admission requirements",
        "source_url": "https://example.com/admission",
        "last_checked": "2026-12-21",
        "text": "Test admission information.",
        "similarity": similarity,
        "distance": 1.0 - similarity,
    }


def test_retrieve_relevant_chunks(
    monkeypatch,
    retriever,
    embedding_client,
):
    mock_search = Mock(
        return_value=[
            make_result("chunk-1", 0.85),
            make_result("chunk-2", 0.67),
            make_result("chunk-3", 0.20),
        ]
    )

    monkeypatch.setattr(
        "studymatch.ai.retriever.search_chunks",
        mock_search,
    )

    results = retriever.retrieve(
        "Admission requirements",
        min_similarity=0.30,
    )

    assert len(results) == 2

    assert results[0].chunk_id == "chunk-1"
    assert results[1].chunk_id == "chunk-2"

    embedding_client.embed_text.assert_called_once_with(
        "Admission requirements"
    )


def test_retrieve_with_program_filter(
    monkeypatch,
    retriever,
    embedding_client,
    engine,
):
    mock_search = Mock(
        return_value=[
            make_result("chunk-1", 0.80, program_id=3),
        ]
    )

    monkeypatch.setattr(
        "studymatch.ai.retriever.search_chunks",
        mock_search,
    )

    results = retriever.retrieve(
        "Admission requirements",
        program_id=3,
        top_k=2,
    )

    conn = (
        engine.connect.return_value
        .__enter__.return_value
    )

    mock_search.assert_called_once_with(
        conn,
        embedding_client.embed_text.return_value,
        top_k=2,
        program_id=3,
    )

    assert results[0].program_id == 3


def test_retrieve_no_results(
    monkeypatch,
    retriever,
):
    monkeypatch.setattr(
        "studymatch.ai.retriever.search_chunks",
        Mock(return_value=[]),
    )

    results = retriever.retrieve(
        "Unknown information"
    )

    assert results == []


def test_retrieve_all_chunks_filtered(
    monkeypatch,
    retriever,
):
    monkeypatch.setattr(
        "studymatch.ai.retriever.search_chunks",
        Mock(
            return_value=[
                make_result("chunk-1", 0.10),
                make_result("chunk-2", 0.15),
            ]
        ),
    )

    results = retriever.retrieve(
        "Unrelated question",
        min_similarity=0.30,
    )

    assert results == []


@pytest.mark.parametrize(
    "question",
    ["", " ", "\n", "a" * 2001],
)
def test_invalid_question(
    retriever,
    embedding_client,
    question,
):
    with pytest.raises(ValueError):
        retriever.retrieve(question)

    embedding_client.embed_text.assert_not_called()


@pytest.mark.parametrize(
    "parameters",
    [
        {"top_k": 0},
        {"top_k": 21},
        {"program_id": -1},
        {"min_similarity": 1.1},
        {"min_similarity": -1.1},
    ],
)
def test_invalid_retrieval_parameters(
    retriever,
    embedding_client,
    parameters,
):
    with pytest.raises(ValueError):
        retriever.retrieve(
            "Test question",
            **parameters,
        )

    embedding_client.embed_text.assert_not_called()
