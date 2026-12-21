
from types import SimpleNamespace
from unittest.mock import Mock

import httpx
import pytest

from openai import APIConnectionError

from studymatch.ai.embeddings import (
    EmbeddingClient,
    EmbeddingError,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSIONS,
    validate_vector,
)


@pytest.fixture
def mock_client():
    return Mock()


@pytest.fixture
def embedding_client(mock_client):
    return EmbeddingClient(client=mock_client)


def make_vector():
    return [1.0] + [0.0] * (
        EMBEDDING_DIMENSIONS - 1
    )


def test_embed_single_text(
    embedding_client,
    mock_client,
):
    vector = make_vector()

    mock_client.embeddings.create.return_value = (
        SimpleNamespace(
            data=[
                SimpleNamespace(
                    index=0,
                    embedding=vector,
                )
            ]
        )
    )

    result = embedding_client.embed_text("Test document")

    assert result == vector
    assert len(result) == EMBEDDING_DIMENSIONS

    mock_client.embeddings.create.assert_called_once_with(
        model=EMBEDDING_MODEL,
        input=["Test document"],
        dimensions=EMBEDDING_DIMENSIONS,
        encoding_format="float",
    )


def test_embed_multiple_texts(
    embedding_client,
    mock_client,
):
    first_vector = make_vector()

    second_vector = (
        [0.0, 1.0]
        + [0.0] * (EMBEDDING_DIMENSIONS - 2)
    )

    mock_client.embeddings.create.return_value = (
        SimpleNamespace(
            data=[
                SimpleNamespace(
                    index=1,
                    embedding=second_vector,
                ),
                SimpleNamespace(
                    index=0,
                    embedding=first_vector,
                ),
            ]
        )
    )

    result = embedding_client.embed_texts(
        ["First document", "Second document"]
    )

    assert result == [
        first_vector,
        second_vector,
    ]


def test_empty_batch(
    embedding_client,
    mock_client,
):
    assert embedding_client.embed_texts([]) == []

    mock_client.embeddings.create.assert_not_called()


@pytest.mark.parametrize("text", ["", " ", "\n"])
def test_empty_text(
    embedding_client,
    mock_client,
    text,
):
    with pytest.raises(ValueError):
        embedding_client.embed_text(text)

    mock_client.embeddings.create.assert_not_called()


@pytest.mark.parametrize(
    "vector",
    [
        [1.0, 2.0],
        [0.0] * EMBEDDING_DIMENSIONS,
        [float("nan")] * EMBEDDING_DIMENSIONS,
        [float("inf")] * EMBEDDING_DIMENSIONS,
    ],
)
def test_invalid_vector(vector):
    with pytest.raises(ValueError):
        validate_vector(vector)


def test_invalid_embedding_response(
    embedding_client,
    mock_client,
):
    mock_client.embeddings.create.return_value = (
        SimpleNamespace(
            data=[
                SimpleNamespace(
                    index=0,
                    embedding=[0.1, 0.2],
                )
            ]
        )
    )

    with pytest.raises(
        EmbeddingError,
        match="invalid embedding",
    ):
        embedding_client.embed_text("Test")


def test_missing_embedding_response(
    embedding_client,
    mock_client,
):
    mock_client.embeddings.create.return_value = (
        SimpleNamespace(data=[])
    )

    with pytest.raises(
        EmbeddingError,
        match="response indexes",
    ):
        embedding_client.embed_text("Test")


def test_embedding_api_error(
    embedding_client,
    mock_client,
):
    request = httpx.Request(
        "POST",
        "https://api.openai.com/v1/embeddings",
    )

    mock_client.embeddings.create.side_effect = (
        APIConnectionError(request=request)
    )

    with pytest.raises(
        EmbeddingError,
        match="Failed to generate embeddings",
    ):
        embedding_client.embed_text("Test")
