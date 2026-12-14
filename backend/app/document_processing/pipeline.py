
from pathlib import Path

from backend.app.document_processing.extractor import extract_text
from backend.app.document_processing.language_detector import detect_language
from backend.app.document_processing.text_normalizer import normalize_text
from backend.app.document_processing.chunker import create_chunks


def process_document(
    file_path: str,
    chunk_size: int = 200,
    overlap: int = 40
) -> dict:

    path = Path(file_path)

    original_text = extract_text(str(path))

    if not original_text.strip():
        raise ValueError("Document contains no extractable text")

    language = detect_language(original_text)
    normalized_text = normalize_text(original_text)

    # Split original and normalized text using identical settings.
    original_chunks = create_chunks(
        original_text,
        chunk_size=chunk_size,
        overlap=overlap
    )

    normalized_chunks = create_chunks(
        normalized_text,
        chunk_size=chunk_size,
        overlap=overlap
    )

    if len(original_chunks) != len(normalized_chunks):
        raise ValueError(
            "Original and normalized chunk counts do not match"
        )

    chunk_records = []

    for index, (original, normalized) in enumerate(
        zip(original_chunks, normalized_chunks)
    ):
        chunk_records.append({
            # Keep chunk IDs independent of detected language.
            "chunk_id": f"{path.name}_chunk_{index + 1}",
            "document_name": path.name,
            "language": language,
            "chunk_index": index,
            "original_text": original,
            "text": normalized
        })

    return {
        "document_name": path.name,
        "language": language,
        "original_text": original_text,
        "normalized_text": normalized_text,
        "total_chunks": len(chunk_records),
        "chunks": chunk_records
    }
