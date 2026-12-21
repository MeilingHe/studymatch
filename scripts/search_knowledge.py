
import argparse

from studymatch.ai.embeddings import EmbeddingClient
from studymatch.ai.vector_store import search_chunks
from studymatch.db.database import engine


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Search the StudyMatch knowledge base."
    )

    parser.add_argument(
        "query",
        type=str,
        help="Natural-language search query.",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=5,
    )

    parser.add_argument(
        "--program-id",
        type=int,
        default=None,
    )

    args = parser.parse_args()

    query = args.query.strip()

    if not query:
        parser.error("Query must not be empty.")

    if len(query) > 2000:
        parser.error("Query is too long.")

    if not 1 <= args.top_k <= 20:
        parser.error("top-k must be between 1 and 20.")

    if (
        args.program_id is not None
        and args.program_id <= 0
    ):
        parser.error("Program ID must be positive.")

    client = EmbeddingClient()

    query_embedding = client.embed_text(query)

    with engine.connect() as conn:
        results = search_chunks(
            conn,
            query_embedding,
            top_k=args.top_k,
            program_id=args.program_id,
        )

    print(f"\nQuery: {query}")
    print(f"Results: {len(results)}")

    if not results:
        print("No matching chunks found.")
        return

    for index, result in enumerate(results, start=1):
        print(f"\n--- Result {index} ---")

        print(
            f"University: {result['university']}"
        )
        print(
            f"Program: {result['program_name']}"
        )
        print(
            f"Title: {result['title']}"
        )
        print(
            f"Similarity: {result['similarity']:.4f}"
        )
        print(
            f"Source: {result['source_url']}"
        )
        print(
            f"Text: {result['text']}"
        )


if __name__ == "__main__":
    main()
