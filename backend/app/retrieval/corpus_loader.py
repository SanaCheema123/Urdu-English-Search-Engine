import json
from pathlib import Path


DEFAULT_CORPUS_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "corpus"
    / "chunks"
    / "all_chunks.jsonl"
)


def load_corpus_chunks(corpus_path=None):
    """
    Load the canonical bilingual JSONL corpus without modifying its source.
    Returns records compatible with BM25Search.fit().
    """
    path = Path(corpus_path) if corpus_path else DEFAULT_CORPUS_PATH

    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")

    chunks = []
    seen_ids = set()

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON at line {line_number}: {exc}"
                ) from exc

            chunk_id = record.get("chunk_id")
            text = record.get("text")
            language = record.get("language")
            document_title = record.get("document_title")

            if not chunk_id or not isinstance(chunk_id, str):
                raise ValueError(f"Missing chunk_id at line {line_number}")

            if chunk_id in seen_ids:
                raise ValueError(f"Duplicate chunk_id: {chunk_id}")

            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"Missing text at line {line_number}")

            if language not in ("en", "ur"):
                raise ValueError(
                    f"Unsupported language at line {line_number}: {language}"
                )

            seen_ids.add(chunk_id)

            chunks.append({
                "chunk_id": chunk_id,
                "document_name": document_title or "Unknown document",
                "language": language,
                "text": text,
                "original_text": text,

                # Preserve original corpus metadata.
                "pair_id": record.get("pair_id"),
                "topic_id": record.get("topic_id"),
                "source": record.get("source"),
                "source_url": record.get("source_url"),
                "license": record.get("license"),
                "license_reference": record.get("license_reference"),
                "chunk_index": record.get("chunk_index"),
                "semantic_relevance": record.get("semantic_relevance"),
            })

    if not chunks:
        raise ValueError(f"No chunks found in corpus: {path}")

    return chunks
