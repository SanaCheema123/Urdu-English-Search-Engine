
import json
from pathlib import Path

from backend.app.document_processing.storage import get_all_chunks


def export_chunks():

    chunks = get_all_chunks()

    if not chunks:
        raise ValueError("No chunks found in the database.")

    export_data = []

    for chunk in chunks:

        export_data.append({
            "chunk_id": chunk["chunk_id"],
            "document_id": chunk["document_id"],
            "document_name": chunk["document_name"],
            "language": chunk["language"],
            "chunk_index": chunk["chunk_index"],
            "original_text": chunk["original_text"],
            "normalized_text": chunk["normalized_text"]
        })

    output_path = (
        Path(__file__).resolve().parent
        / "backend"
        / "data"
        / "processed"
        / "chunks_export.json"
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(
            export_data,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("Export completed successfully!")
    print("Total exported chunks:", len(export_data))
    print("Output file:", output_path)


if __name__ == "__main__":
    export_chunks()
