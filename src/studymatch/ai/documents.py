
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    TypeAdapter,
)


class DocumentMetadata(BaseModel):
    """Metadata shared by documents and chunks."""

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )

    document_id: str = Field(
        min_length=1,
        pattern=r"^[a-z0-9][a-z0-9-]*$",
    )
    program_id: int = Field(gt=0)
    university: str = Field(min_length=1)
    program_name: str = Field(min_length=1)

    document_type: Literal[
        "admission",
        "application",
        "language_requirements",
        "curriculum",
        "program_overview",
    ]

    title: str = Field(min_length=1)
    source_url: HttpUrl
    last_checked: date
    language: Literal["en", "de"]


class Document(DocumentMetadata):
    """A complete knowledge document."""

    text: str = Field(min_length=1)


class Chunk(DocumentMetadata):
    """A searchable section of a document."""

    chunk_id: str = Field(min_length=1)
    chunk_index: int = Field(ge=0)
    token_count: int = Field(gt=0)
    text: str = Field(min_length=1)


def load_documents(file_path: Path) -> list[Document]:
    """Load and validate knowledge documents from JSON."""

    content = file_path.read_text(encoding="utf-8")

    adapter = TypeAdapter(list[Document])
    documents = adapter.validate_json(content)

    if not documents:
        raise ValueError("The knowledge base is empty.")

    document_ids = set()

    for document in documents:
        if document.document_id in document_ids:
            raise ValueError(
                f"Duplicate document ID: {document.document_id}"
            )

        document_ids.add(document.document_id)

    return documents
