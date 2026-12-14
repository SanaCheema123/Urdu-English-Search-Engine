
import csv
import json
import sys
from pathlib import Path


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from backend.app.document_processing.chunker import create_chunks


CORPUS_DIR = PROJECT_ROOT / "backend" / "data" / "corpus"

MANIFEST_PATH = (
    CORPUS_DIR
    / "metadata"
    / "approved_corpus_manifest.jsonl"
)

ENGLISH_DIR = CORPUS_DIR / "processed" / "en"
URDU_DIR = CORPUS_DIR / "processed" / "ur"

OUTPUT_DIR = CORPUS_DIR / "chunks"

REPORT_PATH = (
    CORPUS_DIR
    / "metadata"
    / "chunking_report.csv"
)

CHUNK_SIZE = 200
OVERLAP = 40


# ============================================================
# READ APPROVED MANIFEST
# ============================================================

def read_manifest():

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(
            f"Approved manifest not found: {MANIFEST_PATH}"
        )

    records = []

    with open(
        MANIFEST_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                record = json.loads(line)

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON at manifest line {line_number}: {error}"
                )

            records.append(record)

    if not records:
        raise ValueError("Approved manifest is empty")

    return records


# ============================================================
# PROCESS ONE ARTICLE
# ============================================================

def process_article(pair, language, source_path):

    # Validate language code
    if language not in ("en", "ur"):
        raise ValueError(
            f"Unsupported language code: {language}"
        )

    # Actual manifest uses "english" and "urdu"
    manifest_key = {
        "en": "english",
        "ur": "urdu"
    }[language]

    if manifest_key not in pair:
        raise KeyError(
            f"Missing '{manifest_key}' metadata for {pair['pair_id']}"
        )

    language_metadata = pair[manifest_key]

    # Validate required metadata
    required_fields = [
        "title",
        "url",
        "page_id",
        "revision_id"
    ]

    for field in required_fields:

        if field not in language_metadata:
            raise KeyError(
                f"Missing field '{field}' in {manifest_key} metadata"
            )

    # Read normalized article
    text = source_path.read_text(
        encoding="utf-8"
    )

    if not text.strip():
        raise ValueError(
            f"Empty processed article: {source_path}"
        )

    # Generate word-based chunks
    chunks = create_chunks(
        text,
        chunk_size=CHUNK_SIZE,
        overlap=OVERLAP
    )

    if not chunks:
        raise ValueError(
            f"No chunks generated: {source_path}"
        )

    records = []

    for index, chunk_text in enumerate(chunks):

        record = {

            "chunk_id": (
                f"{language}_{pair['pair_id']}_chunk_{index + 1}"
            ),

            "pair_id": pair["pair_id"],

            "topic_id": pair["topic_id"],

            "language": language,

            "document_title": language_metadata["title"],

            "source": pair["source"],

            "source_url": language_metadata["url"],

            "page_id": language_metadata["page_id"],

            "revision_id": language_metadata["revision_id"],

            "license": pair["license"],

            "license_reference": pair["license_reference"],

            "semantic_relevance": pair["semantic_relevance"],

            "chunk_index": index,

            "chunk_size": CHUNK_SIZE,

            "overlap": OVERLAP,

            "word_count": len(chunk_text.split()),

            "text": chunk_text

        }

        records.append(record)

    return records


# ============================================================
# SAVE JSONL
# ============================================================

def save_jsonl(output_path, records):

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        for record in records:

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False
                ) + "\n"
            )


# ============================================================
# MAIN CHUNKING PIPELINE
# ============================================================

def main():

    print("=" * 60)
    print("APPROVED CORPUS DOCUMENT CHUNKING")
    print("=" * 60)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    pairs = read_manifest()

    english_records = []
    urdu_records = []

    report_rows = []

    seen_pair_ids = set()

    # --------------------------------------------------------
    # Process every approved pair
    # --------------------------------------------------------

    for pair in pairs:

        pair_id = pair["pair_id"]

        if pair_id in seen_pair_ids:
            raise ValueError(
                f"Duplicate pair ID in manifest: {pair_id}"
            )

        seen_pair_ids.add(pair_id)

        if pair.get("final_decision") != "KEEP":
            raise ValueError(
                f"Non-approved pair found in manifest: {pair_id}"
            )

        print(f"\nProcessing: {pair_id}")

        language_configs = [

            ("en", ENGLISH_DIR, english_records),

            ("ur", URDU_DIR, urdu_records)

        ]

        for language, folder, collection in language_configs:

            source_path = folder / f"{pair_id}.txt"

            if not source_path.is_file():

                raise FileNotFoundError(
                    f"Processed article missing: {source_path}"
                )

            records = process_article(
                pair,
                language,
                source_path
            )

            collection.extend(records)

            word_count = len(
                source_path.read_text(
                    encoding="utf-8"
                ).split()
            )

            report_rows.append({

                "pair_id": pair_id,

                "topic_id": pair["topic_id"],

                "language": language,

                "total_words": word_count,

                "total_chunks": len(records),

                "chunk_size": CHUNK_SIZE,

                "overlap": OVERLAP,

                "status": "SUCCESS"

            })

            print(
                f"  {language.upper()}: "
                f"{word_count} words -> "
                f"{len(records)} chunks"
            )

    # --------------------------------------------------------
    # Combine records
    # --------------------------------------------------------

    all_records = (
        english_records + urdu_records
    )

    # --------------------------------------------------------
    # Validate unique chunk IDs
    # --------------------------------------------------------

    chunk_ids = [
        record["chunk_id"]
        for record in all_records
    ]

    if len(chunk_ids) != len(set(chunk_ids)):

        raise ValueError(
            "Duplicate chunk IDs detected"
        )

    # --------------------------------------------------------
    # Save chunk files
    # --------------------------------------------------------

    save_jsonl(
        OUTPUT_DIR / "english_chunks.jsonl",
        english_records
    )

    save_jsonl(
        OUTPUT_DIR / "urdu_chunks.jsonl",
        urdu_records
    )

    save_jsonl(
        OUTPUT_DIR / "all_chunks.jsonl",
        all_records
    )

    # --------------------------------------------------------
    # Save processing report
    # --------------------------------------------------------

    report_fields = [

        "pair_id",
        "topic_id",
        "language",
        "total_words",
        "total_chunks",
        "chunk_size",
        "overlap",
        "status"

    ]

    with open(
        REPORT_PATH,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=report_fields
        )

        writer.writeheader()

        writer.writerows(report_rows)

    # --------------------------------------------------------
    # Final summary
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("CHUNKING SUMMARY")
    print("=" * 60)

    print("Approved pairs:", len(pairs))

    print("English articles:", len(english_records) if False else len([
        row for row in report_rows if row["language"] == "en"
    ]))

    print("Urdu articles:", len([
        row for row in report_rows if row["language"] == "ur"
    ]))

    print("English chunks:", len(english_records))

    print("Urdu chunks:", len(urdu_records))

    print("Total chunks:", len(all_records))

    print("Unique chunk IDs:", len(set(chunk_ids)))

    print(
        "Duplicate chunk IDs:",
        len(chunk_ids) - len(set(chunk_ids))
    )

    print("\nChunk size:", CHUNK_SIZE, "words")

    print("Overlap:", OVERLAP, "words")

    print("\nOutput directory:")
    print(OUTPUT_DIR)

    print("\nChunking report:")
    print(REPORT_PATH)

    print("\nSTATUS: PASS")

    print("=" * 60)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        print("\nCHUNKING FAILED")
        print("Error:", error)

        raise
