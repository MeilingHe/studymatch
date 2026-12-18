
import argparse
from pathlib import Path

from studymatch.ai.documents import load_documents
from studymatch.ai.chunking import chunk_documents


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Prepare the StudyMatch knowledge base."
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/knowledge/documents.json"),
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/knowledge/chunks.jsonl"),
    )

    parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
    )

    parser.add_argument(
        "--overlap",
        type=int,
        default=50,
    )

    args = parser.parse_args()

    documents = load_documents(args.input)

    chunks = chunk_documents(
        documents,
        chunk_size=args.chunk_size,
        overlap=args.overlap,
    )

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with args.output.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            file.write(chunk.model_dump_json() + "\n")

    print("Knowledge preparation completed.")
    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")

    print(
        f"Programs covered: "
        f"{len({doc.program_id for doc in documents})}"
    )

    print(
        f"Universities covered: "
        f"{len({doc.university for doc in documents})}"
    )

    print(
        f"Total chunk tokens: "
        f"{sum(chunk.token_count for chunk in chunks)}"
    )

    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
