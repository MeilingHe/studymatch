
import argparse

from studymatch.ai.agent import (
    AgentService,
    AgentError,
)
from studymatch.ai.config import AIConfigurationError
from studymatch.ai.embeddings import EmbeddingError
from studymatch.ai.llm_client import LLMError
from studymatch.db.database import engine


def main():
    parser = argparse.ArgumentParser(
        description="Run the StudyMatch AI Agent."
    )

    parser.add_argument(
        "question",
        type=str,
        help="Natural-language question.",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Return the complete result as JSON.",
    )

    args = parser.parse_args()

    agent = AgentService(engine=engine)

    try:
        result = agent.run(args.question)

    except (
        AgentError,
        LLMError,
        EmbeddingError,
        AIConfigurationError,
        ValueError,
    ) as exc:
        parser.exit(
            status=1,
            message=f"Agent request failed: {exc}\n",
        )

    if args.json:
        print(result.model_dump_json(indent=2))
        return

    print("\nQuestion:")
    print(args.question)

    print("\nStudyMatch AI Agent:")
    print(result.answer)

    print(f"\nStatus: {result.status}")

    print("\nTool execution trace:")

    for index, tool in enumerate(
        result.tool_trace,
        start=1,
    ):
        status = "SUCCESS" if tool.ok else "ERROR"

        print(
            f"{index}. {tool.name} — {status}"
        )

    if result.sources:
        print("\nSources:")

        for source in result.sources:
            print(
                f"\n[{source.source_id}] "
                f"{source.university} — "
                f"{source.program_name}"
            )

            print(f"Title: {source.title}")
            print(f"URL: {source.source_url}")
            print(f"Last checked: {source.last_checked}")


if __name__ == "__main__":
    main()
