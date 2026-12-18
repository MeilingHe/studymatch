
import pytest

from studymatch.ai.chunking import (
    clean_text,
    count_tokens,
    chunk_text,
    chunk_document,
    chunk_documents,
)
from studymatch.ai.documents import Document


@pytest.fixture
def document():
    return Document(
        document_id="test-admission",
        program_id=1,
        university="Test University",
        program_name="Computer Science",
        document_type="admission",
        title="Admission requirements",
        source_url="https://example.com/admission",
        last_checked="2026-12-17",
        language="en",
        text="one two three four five six seven eight",
    )


def test_clean_text():
    assert clean_text(
        "Hello\n\n  world\t"
    ) == "Hello world"


def test_count_tokens():
    assert count_tokens("Hello world") > 0
    assert count_tokens("") == 0


@pytest.mark.parametrize("text", ["", " ", "\n"])
def test_empty_text(text):
    assert chunk_text(text) == []


def test_short_text():
    text = "This is a short document."

    chunks = chunk_text(
        text,
        chunk_size=500,
        overlap=50,
    )

    assert chunks == [text]


def test_chunk_overlap():
    text = "one two three four five six seven eight"

    chunks = chunk_text(
        text,
        chunk_size=4,
        overlap=1,
    )

    assert chunks == [
        "one two three four",
        "four five six seven",
        "seven eight",
    ]


def test_chunk_size_limit():
    text = "Master's program requirements. " * 200

    chunks = chunk_text(
        text,
        chunk_size=100,
        overlap=10,
    )

    assert len(chunks) > 1

    assert all(
        count_tokens(chunk) <= 100
        for chunk in chunks
    )


@pytest.mark.parametrize(
    ("chunk_size", "overlap"),
    [
        (0, 0),
        (-1, 0),
        (100, -1),
        (100, 100),
        (100, 101),
    ],
)
def test_invalid_chunk_configuration(
    chunk_size,
    overlap,
):
    with pytest.raises(ValueError):
        chunk_text(
            "Test document",
            chunk_size=chunk_size,
            overlap=overlap,
        )


def test_chunk_document_preserves_metadata(document):
    chunks = chunk_document(
        document,
        chunk_size=4,
        overlap=1,
    )

    assert len(chunks) == 3

    for index, chunk in enumerate(chunks):
        assert chunk.document_id == document.document_id
        assert chunk.program_id == document.program_id
        assert chunk.source_url == document.source_url
        assert chunk.university == document.university
        assert chunk.last_checked == document.last_checked
        assert chunk.chunk_index == index
        assert chunk.token_count == count_tokens(chunk.text)
        assert chunk.chunk_id == f"test-admission-{index:03d}"


def test_chunk_multiple_documents(document):
    second_document = document.model_copy(
        update={"document_id": "second-document"}
    )

    chunks = chunk_documents(
        [document, second_document],
        chunk_size=4,
        overlap=1,
    )

    assert len(chunks) == 6

    assert len({
        chunk.chunk_id for chunk in chunks
    }) == 6


def test_german_text():
    text = (
        "Die Zulassungsvoraussetzungen für den "
        "Masterstudiengang müssen erfüllt werden."
    )

    chunks = chunk_text(
        text,
        chunk_size=10,
        overlap=2,
    )

    assert chunks

    assert all(
        count_tokens(chunk) <= 10
        for chunk in chunks
    )

    assert all("\ufffd" not in chunk for chunk in chunks)
