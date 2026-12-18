
import json

import pytest
from pydantic import ValidationError

from studymatch.ai.documents import load_documents


@pytest.fixture
def document_data():
    return {
        "document_id": "test-admission",
        "program_id": 1,
        "university": "Test University",
        "program_name": "Computer Science",
        "document_type": "admission",
        "title": "Admission requirements",
        "source_url": "https://example.com/admission",
        "last_checked": "2026-12-17",
        "language": "en",
        "text": "This is a test document.",
    }


def write_documents(tmp_path, documents):
    path = tmp_path / "documents.json"

    path.write_text(
        json.dumps(documents),
        encoding="utf-8",
    )

    return path


def test_load_valid_documents(tmp_path, document_data):
    path = write_documents(
        tmp_path,
        [document_data],
    )

    documents = load_documents(path)

    assert len(documents) == 1
    assert documents[0].document_id == "test-admission"
    assert documents[0].program_id == 1


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("text", ""),
        ("text", "   "),
        ("program_id", 0),
        ("source_url", "invalid-url"),
        ("language", "invalid"),
        ("document_type", "unknown"),
        ("last_checked", "not-a-date"),
    ],
)
def test_invalid_document(
    tmp_path,
    document_data,
    field,
    value,
):
    document_data[field] = value

    path = write_documents(
        tmp_path,
        [document_data],
    )

    with pytest.raises(ValidationError):
        load_documents(path)


def test_missing_source_url(tmp_path, document_data):
    del document_data["source_url"]

    path = write_documents(
        tmp_path,
        [document_data],
    )

    with pytest.raises(ValidationError):
        load_documents(path)


def test_duplicate_document_ids(tmp_path, document_data):
    path = write_documents(
        tmp_path,
        [document_data, document_data],
    )

    with pytest.raises(
        ValueError,
        match="Duplicate document ID",
    ):
        load_documents(path)


def test_empty_knowledge_base(tmp_path):
    path = write_documents(tmp_path, [])

    with pytest.raises(
        ValueError,
        match="knowledge base is empty",
    ):
        load_documents(path)
