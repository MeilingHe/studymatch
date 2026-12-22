
import json
from unittest.mock import Mock

import pytest

from studymatch.ai.retriever import RetrievedChunk
from studymatch.ai.tools import (
    TOOL_DEFINITIONS,
    ToolExecutor,
)


@pytest.fixture
def executor():
    return ToolExecutor(
        engine=Mock(),
        retriever=Mock(),
    )


def make_program(program_id: int):
    return {
        "program_id": program_id,
        "university": "Test University",
        "program_name": "Computer Science",
        "source_url": "https://example.com/program",
        "last_checked": "2026-12-22",
        "degree": "MSc",
        "credits": 120,
    }


def test_tool_definitions():
    assert len(TOOL_DEFINITIONS) == 4

    for tool in TOOL_DEFINITIONS:
        assert tool["type"] == "function"
        assert tool["strict"] is True

        parameters = tool["parameters"]

        assert parameters["additionalProperties"] is False

        assert set(parameters["required"]) == set(
            parameters["properties"]
        )


def test_search_programs(executor):
    executor._query_rows = Mock(
        return_value=[
            make_program(1),
            make_program(2),
        ]
    )

    result = executor.execute(
        "search_programs",
        json.dumps({
            "search": None,
            "university": None,
            "language": "English",
            "limit": 10,
        }),
    )

    assert result["ok"] is True
    assert len(result["programs"]) == 2

    assert (
        result["programs"][0]["source_id"]
        == "S1"
    )

    assert len(executor.source_map) == 2

    assert "source_url" not in result["programs"][0]


def test_get_program_details(executor):
    executor._query_rows = Mock(
        return_value=[make_program(1)]
    )

    result = executor.execute(
        "get_program_details",
        '{"program_id": 1}',
    )

    assert result["ok"] is True
    assert result["program"]["program_id"] == 1


def test_program_not_found(executor):
    executor._query_rows = Mock(
        return_value=[]
    )

    result = executor.execute(
        "get_program_details",
        '{"program_id": 99999}',
    )

    assert result["program"] is None
    assert executor.source_map == {}


def test_compare_preserves_order(executor):
    executor._query_rows = Mock(
        return_value=[
            make_program(1),
            make_program(2),
        ]
    )

    result = executor.execute(
        "compare_programs",
        '{"program_ids": [2, 1]}',
    )

    assert [
        program["program_id"]
        for program in result["programs"]
    ] == [2, 1]


def test_compare_missing_program(executor):
    executor._query_rows = Mock(
        return_value=[make_program(1)]
    )

    result = executor.execute(
        "compare_programs",
        '{"program_ids": [1, 99999]}',
    )

    assert result["missing_program_ids"] == [99999]


def test_retrieve_knowledge(executor):
    chunk = RetrievedChunk(
        chunk_id="test-admission-000",
        program_id=1,
        university="Test University",
        program_name="Computer Science",
        document_type="admission",
        title="Admission requirements",
        source_url="https://example.com/admission",
        last_checked="2026-12-22",
        text="Test admission information.",
        similarity=0.85,
    )

    executor.retriever.retrieve.return_value = [chunk]

    result = executor.execute(
        "retrieve_knowledge",
        json.dumps({
            "question": "Admission requirements",
            "program_id": 1,
            "top_k": 3,
        }),
    )

    assert result["ok"] is True
    assert len(result["chunks"]) == 1
    assert result["chunks"][0]["source_id"] == "S1"

    assert executor.source_map["S1"].chunk_id == (
        "test-admission-000"
    )

    executor.retriever.retrieve.assert_called_once_with(
        "Admission requirements",
        top_k=3,
        program_id=1,
    )


def test_source_ids_are_reused(executor):
    executor._query_rows = Mock(
        return_value=[make_program(1)]
    )

    first = executor.execute(
        "get_program_details",
        '{"program_id": 1}',
    )

    second = executor.execute(
        "get_program_details",
        '{"program_id": 1}',
    )

    assert (
        first["program"]["source_id"]
        == second["program"]["source_id"]
    )

    assert len(executor.source_map) == 1


@pytest.mark.parametrize(
    ("name", "arguments"),
    [
        ("get_program_details", '{"program_id": -1}'),
        ("get_program_details", '{"program_id": "1"}'),
        ("get_program_details", '{"program_id": 1, "extra": 2}'),
        ("compare_programs", '{"program_ids": [1, 1]}'),
        ("compare_programs", '{"program_ids": [1, 2, 3, 4]}'),
        ("get_program_details", "invalid JSON"),
        ("retrieve_knowledge", '{"question": "Test", "program_id": null, "top_k": 100}'),
    ],
)
def test_invalid_tool_arguments(
    executor,
    name,
    arguments,
):
    result = executor.execute(
        name,
        arguments,
    )

    assert result["ok"] is False

    assert result["error"] == (
        "invalid_tool_arguments"
    )

    executor.engine.connect.assert_not_called()
    executor.retriever.retrieve.assert_not_called()


def test_unknown_tool(executor):
    result = executor.execute(
        "delete_all_programs",
        "{}",
    )

    assert result["ok"] is False
    assert result["error"] == "unknown_tool"

    executor.engine.connect.assert_not_called()
