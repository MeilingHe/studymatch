
import argparse

from studymatch.ai.retriever import (
    DEFAULT_TOP_K,
    DEFAULT_MIN_SIMILARITY,
    Retriever,
)
from studymatch.ai.rag import RAGService, RAGError
from studymatch.ai.embeddings import EmbeddingError
from studymatch.ai.llm_client import LLMError
from studymatch.ai.config import AIConfigurationError

from studymatch.db.database import engine


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Ask the StudyMatch knowledge base."
    )

    parser.add_argument(
        "question",
        type=str,
        help="Natural-language question.",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=DEFAULT_TOP_K,
    )

    parser.add_argument(
        "--program-id",
        type=int,
        default=None,
    )

    parser.add_argument(
        "--min-similarity",
        type=float,
        default=DEFAULT_MIN_SIMILARITY,
    )

    parser.add_argument(
        "--json",
        action="store_true",
        help="Return the complete result as JSON.",
    )

    args = parser.parse_args()

    retriever = Retriever(engine=engine)

    rag_service = RAGService(
        retriever=retriever,
    )

    try:
        result = rag_service.answer(
            args.question,
            top_k=args.top_k,
            program_id=args.program_id,
            min_similarity=args.min_similarity,
        )

    except (
        ValueError,
        EmbeddingError,
        LLMError,
        RAGError,
        AIConfigurationError,
    ) as exc:
        parser.exit(
            status=1,
            message=f"RAG request failed: {exc}\n",
        )

    if args.json:
        print(result.model_dump_json(indent=2))
        return

    print("\nQuestion:")
    print(args.question)

    print("\nStudyMatch AI:")
    print(result.answer)

    print(f"\nStatus: {result.status}")
    print(f"Relevant chunks: {result.retrieved_count}")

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

            print(
                f"Similarity: {source.similarity:.4f}"
            )


if __name__ == "__main__":
    main()
