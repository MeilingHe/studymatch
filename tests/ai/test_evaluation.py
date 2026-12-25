import pytest

from studymatch.ai.evaluation import (
    citations_are_valid,
    expected_tool_used,
    hit_at_k,
    only_allowed_tools_used,
    recall_at_k,
    reciprocal_rank,
)


def test_hit_at_k():
    assert hit_at_k(
        ["D1", "D2", "D3"],
        ["D2"],
    ) == 1.0


def test_hit_at_k_no_match():
    assert hit_at_k(
        ["D1", "D2"],
        ["D5"],
    ) == 0.0


def test_recall_at_k():
    assert recall_at_k(
        ["D1", "D2", "D3"],
        ["D2", "D4"],
    ) == 0.5


def test_recall_does_not_count_duplicates():
    assert recall_at_k(
        ["D2", "D2", "D2"],
        ["D2", "D4"],
    ) == 0.5


def test_recall_requires_ground_truth():
    with pytest.raises(ValueError):
        recall_at_k(["D1"], [])


def test_reciprocal_rank():
    assert reciprocal_rank(
        ["D1", "D2", "D3"],
        ["D2"],
    ) == 0.5


@pytest.mark.parametrize(
    "answer,sources,required,expected",
    [
        (
            "Example answer [S1]",
            [{"source_id": "S1"}],
            True,
            True,
        ),
        (
            "Example answer [S9]",
            [{"source_id": "S1"}],
            True,
            False,
        ),
        (
            "Answer without citations",
            [],
            True,
            False,
        ),
        (
            "Insufficient information",
            [],
            False,
            True,
        ),
    ],
)
def test_citation_validation(
    answer,
    sources,
    required,
    expected,
):
    assert citations_are_valid(
        answer,
        sources,
        required,
    ) == expected


def test_expected_tool_used():
    assert expected_tool_used(
        ["search_programs", "compare_programs"],
        ["compare_programs"],
    )


def test_expected_tool_not_used():
    assert not expected_tool_used(
        ["search_programs"],
        ["retrieve_knowledge"],
    )


def test_only_allowed_tools():
    assert only_allowed_tools_used(
        ["search_programs", "retrieve_knowledge"]
    )


def test_disallowed_tool():
    assert not only_allowed_tools_used(
        ["delete_programs"]
    )