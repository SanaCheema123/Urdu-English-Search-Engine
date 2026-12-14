
import csv
import json
import sys
from pathlib import Path


# Project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Make project imports available
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.document_processing.text_normalizer import normalize_text


# Input manifest
MANIFEST_PATH = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata/approved_corpus_manifest.jsonl"
)

# Output directories
PROCESSED_EN_DIR = (
    PROJECT_ROOT / "backend/data/corpus/processed/en"
)

PROCESSED_UR_DIR = (
    PROJECT_ROOT / "backend/data/corpus/processed/ur"
)

# Processing report
REPORT_PATH = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata/processing_report.csv"
)


def load_manifest():
    """Load approved corpus manifest."""

    records = []

    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                records.append(json.loads(line))

            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON at line {line_number}: {error}"
                )

    return records


def process_article(source_path, output_path):
    """Read, normalize and save one article."""

    if not source_path.is_file():
        raise FileNotFoundError(
            f"Source article not found: {source_path}"
        )

    original_text = source_path.read_text(
        encoding="utf-8"
    )

    if not original_text.strip():
        raise ValueError(
            f"Source article is empty: {source_path}"
        )

    normalized_text = normalize_text(original_text)

    if not normalized_text:
        raise ValueError(
            f"Normalized article is empty: {source_path}"
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path.write_text(
        normalized_text,
        encoding="utf-8"
    )

    return {
        "original_characters": len(original_text),
        "normalized_characters": len(normalized_text),
        "output_file": str(output_path.relative_to(PROJECT_ROOT))
    }


def process_corpus(records):
    """Process all approved English and Urdu articles."""

    report_records = []

    for record in records:

        pair_id = record["pair_id"]
        topic_id = record["topic_id"]

        print(f"\nProcessing: {topic_id}")

        # English article
        english_source = (
            PROJECT_ROOT / record["english"]["file"]
        )

        english_output = (
            PROCESSED_EN_DIR / f"{pair_id}.txt"
        )

        english_result = process_article(
            english_source,
            english_output
        )

        report_records.append({
            "pair_id": pair_id,
            "topic_id": topic_id,
            "language": "en",
            "source_file": record["english"]["file"],
            "processed_file": english_result["output_file"],
            "original_characters": english_result["original_characters"],
            "normalized_characters": english_result["normalized_characters"],
            "status": "SUCCESS"
        })

        print(
            "  English:",
            english_result["original_characters"],
            "->",
            english_result["normalized_characters"]
        )

        # Urdu article
        urdu_source = (
            PROJECT_ROOT / record["urdu"]["file"]
        )

        urdu_output = (
            PROCESSED_UR_DIR / f"{pair_id}.txt"
        )

        urdu_result = process_article(
            urdu_source,
            urdu_output
        )

        report_records.append({
            "pair_id": pair_id,
            "topic_id": topic_id,
            "language": "ur",
            "source_file": record["urdu"]["file"],
            "processed_file": urdu_result["output_file"],
            "original_characters": urdu_result["original_characters"],
            "normalized_characters": urdu_result["normalized_characters"],
            "status": "SUCCESS"
        })

        print(
            "  Urdu:",
            urdu_result["original_characters"],
            "->",
            urdu_result["normalized_characters"]
        )

    return report_records


def save_processing_report(report_records):
    """Save processing statistics to CSV."""

    fieldnames = [
        "pair_id",
        "topic_id",
        "language",
        "source_file",
        "processed_file",
        "original_characters",
        "normalized_characters",
        "status"
    ]

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        REPORT_PATH,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(report_records)


def main():

    print("=" * 60)
    print("APPROVED CORPUS TEXT NORMALIZATION")
    print("=" * 60)

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(MANIFEST_PATH)

    records = load_manifest()

    if len(records) != 12:
        raise ValueError(
            f"Expected 12 approved pairs, found {len(records)}"
        )

    PROCESSED_EN_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    PROCESSED_UR_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    report_records = process_corpus(records)

    save_processing_report(report_records)

    successful = sum(
        row["status"] == "SUCCESS"
        for row in report_records
    )

    english_count = sum(
        row["language"] == "en"
        for row in report_records
    )

    urdu_count = sum(
        row["language"] == "ur"
        for row in report_records
    )

    print("\n" + "=" * 60)
    print("NORMALIZATION SUMMARY")
    print("=" * 60)

    print("Approved pairs:", len(records))
    print("Processed articles:", len(report_records))
    print("English articles:", english_count)
    print("Urdu articles:", urdu_count)
    print("Successful:", successful)
    print("Failed:", len(report_records) - successful)

    print("\nOutput directories:")
    print(PROCESSED_EN_DIR)
    print(PROCESSED_UR_DIR)

    print("\nProcessing report:")
    print(REPORT_PATH)

    if successful == 24:
        print("\nSTATUS: PASS")
    else:
        print("\nSTATUS: CHECK REQUIRED")

    print("=" * 60)


if __name__ == "__main__":
    main()
