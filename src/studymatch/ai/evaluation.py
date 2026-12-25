import re
from collections.abc import Sequence


ALLOWED_TOOLS = {
    "search_programs",
    "get_program_details",
    "compare_programs",
    "retrieve_knowledge",
}


def hit_at_k(
    retrieved_ids: Sequence[str],
    relevant_ids: Sequence[str],
    k: int = 5,
) -> float:
    return float(
        bool(set(retrieved_ids[:k]) & set(relevant_ids))
    )


def recall_at_k(
    retrieved_ids: Sequence[str],
    relevant_ids: Sequence[str],
    k: int = 5,
) -> float:
    relevant = set(relevant_ids)

    if not relevant:
        raise ValueError("Relevant IDs must not be empty.")

    retrieved = set(retrieved_ids[:k])

    return len(retrieved & relevant) / len(relevant)


def reciprocal_rank(
    retrieved_ids: Sequence[str],
    relevant_ids: Sequence[str],
    k: int = 5,
) -> float:
    relevant = set(relevant_ids)

    for rank, item_id in enumerate(
        retrieved_ids[:k],
        start=1,
    ):
        if item_id in relevant:
            return 1.0 / rank

    return 0.0


def extract_citations(answer: str) -> set[str]:
    return set(re.findall(r"\[(S\d+)\]", answer))


def citations_are_valid(
    answer: str,
    sources: list[dict],
    required: bool = True,
) -> bool:
    cited_ids = extract_citations(answer)

    available_ids = {
        source["source_id"].strip("[]")
        for source in sources
        if isinstance(source.get("source_id"), str)
    }

    if required and not cited_ids:
        return False

    return cited_ids.issubset(available_ids)


def expected_tool_used(
    actual_tools: list[str],
    expected_any: list[str],
) -> bool:
    if not expected_any:
        return True

    return bool(
        set(actual_tools) & set(expected_any)
    )


def only_allowed_tools_used(
    actual_tools: list[str],
) -> bool:
    return set(actual_tools).issubset(ALLOWED_TOOLS)