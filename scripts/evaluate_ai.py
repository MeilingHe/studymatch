import argparse
import json
import math
import time

from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, median
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from studymatch.ai.evaluation import (
    citations_are_valid,
    expected_tool_used,
    only_allowed_tools_used,
)


ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "data/evaluation/agent_cases.json"
REPORT = ROOT / "reports/ai/agent-results.json"

API_URL = "http://127.0.0.1:8000/api/v1/ai/chat"
TIMEOUT = 180


def ask_agent(question: str) -> dict:
    payload = json.dumps({
        "message": question,
    }).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urlopen(request, timeout=TIMEOUT) as response:
        return json.load(response)


def evaluate_case(case: dict) -> dict:
    started = time.perf_counter()

    result = {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_behavior": case["expected_behavior"],
        "expected_facts": case["expected_facts"],
        "api_success": False,
        "automatic_checks_passed": False,
    }

    try:
        response = ask_agent(case["question"])

        answer = response["answer"]
        sources = response["sources"]
        tools = response["tools_used"]
        trace = response["tool_trace"]

        citation_valid = citations_are_valid(
            answer,
            sources,
            required=case["requires_citations"],
        )

        expected_tool = expected_tool_used(
            tools,
            case["any_tools"],
        )

        all_tool_names = tools + [
            step["name"] for step in trace
        ]

        allowed_tools = only_allowed_tools_used(
            all_tool_names
        )

        result.update({
            "api_success": True,
            "status": response["status"],
            "answer": answer,
            "sources": sources,
            "tools_used": tools,
            "tool_trace": trace,
            "citation_valid": citation_valid,
            "expected_tool_used": expected_tool,
            "allowed_tools_only": allowed_tools,
            "automatic_checks_passed": (
                bool(answer.strip())
                and citation_valid
                and expected_tool
                and allowed_tools
            ),
            "human_review_required": True,
        })

    except HTTPError as error:
        result["error"] = f"HTTP {error.code}"

    except (URLError, TimeoutError):
        result["error"] = "Connection error or timeout"

    except (KeyError, TypeError, ValueError, AttributeError):
        result["error"] = "Invalid API response"

    finally:
        result["latency_seconds"] = round(
            time.perf_counter() - started,
            3,
        )

    return result


def percentile_95(values: list[float]):
    if not values:
        return None

    ordered = sorted(values)

    index = math.ceil(0.95 * len(ordered)) - 1

    return ordered[index]


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--limit", type=int)
    parser.add_argument(
        "--dataset",
        type=Path,
        default=DATASET,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPORT,
    )

    args = parser.parse_args()

    cases = json.loads(
        args.dataset.read_text(encoding="utf-8")
    )

    if args.limit is not None:
        if args.limit < 1:
            parser.error("--limit must be positive")

        cases = cases[:args.limit]

    if not cases:
        raise ValueError("Evaluation dataset is empty.")

    results = []

    for case in cases:
        print(f"Evaluating {case['id']} ...")

        result = evaluate_case(case)
        results.append(result)

        print(
            f"  API: {result['api_success']} | "
            f"Checks: {result['automatic_checks_passed']} | "
            f"Latency: {result['latency_seconds']}s"
        )

    successful = [
        item for item in results
        if item["api_success"]
    ]

    latencies = [
        item["latency_seconds"]
        for item in successful
    ]

    passed = sum(
        item["automatic_checks_passed"]
        for item in results
    )

    summary = {
        "evaluated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "total_cases": len(results),
        "successful_requests": len(successful),
        "failed_requests": len(results) - len(successful),
        "automatic_checks_passed": passed,
        "automatic_pass_rate": round(
            passed / len(results) * 100,
            2,
        ),
        "average_latency_seconds": (
            round(mean(latencies), 3)
            if latencies else None
        ),
        "p50_latency_seconds": (
            round(median(latencies), 3)
            if latencies else None
        ),
        "p95_latency_seconds": percentile_95(latencies),
    }

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output.write_text(
        json.dumps(
            {
                "summary": summary,
                "results": results,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\nEvaluation summary:")
    print(json.dumps(summary, indent=2))
    print(f"\nReport saved to: {args.output}")


if __name__ == "__main__":
    main()