import json
from pathlib import Path
from statistics import mean

from studymatch.db.database import engine
from studymatch.ai.retriever import Retriever
from studymatch.ai.evaluation import (
    hit_at_k,
    recall_at_k,
    reciprocal_rank,
)


ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "data/evaluation/retrieval_cases.json"
REPORT = ROOT / "reports/ai/retrieval-results.json"

TOP_K = 5


def main():
    cases = json.loads(DATASET.read_text(encoding="utf-8"))

    if not cases:
        raise ValueError("Evaluation dataset is empty.")

    for case in cases:
        ids = case["relevant_chunk_ids"]

        if not ids or any(
            item.startswith("REPLACE_") for item in ids
        ):
            raise ValueError(
                f"Verify relevant chunks for {case['id']}"
            )

    retriever = Retriever(engine)

    results = []

    try:
        for case in cases:
            chunks = retriever.retrieve(
                case["question"],
                top_k=TOP_K,
            )

            retrieved_ids = [
                str(chunk.chunk_id)
                for chunk in chunks
            ]

            relevant_ids = case["relevant_chunk_ids"]

            result = {
                "id": case["id"],
                "question": case["question"],
                "retrieved_ids": retrieved_ids,
                "relevant_ids": relevant_ids,
                "hit": hit_at_k(
                    retrieved_ids, relevant_ids, TOP_K
                ),
                "recall": recall_at_k(
                    retrieved_ids, relevant_ids, TOP_K
                ),
                "reciprocal_rank": reciprocal_rank(
                    retrieved_ids, relevant_ids, TOP_K
                ),
            }

            results.append(result)

            print(
                case["id"],
                "Recall:",
                result["recall"],
            )

        summary = {
            "total_cases": len(results),
            "top_k": TOP_K,
            "hit_rate_at_k": mean(
                item["hit"] for item in results
            ),
            "recall_at_k": mean(
                item["recall"] for item in results
            ),
            "mrr_at_k": mean(
                item["reciprocal_rank"] for item in results
            ),
        }

        REPORT.parent.mkdir(parents=True, exist_ok=True)

        REPORT.write_text(
            json.dumps(
                {
                    "summary": summary,
                    "results": results,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        print(json.dumps(summary, indent=2))

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()