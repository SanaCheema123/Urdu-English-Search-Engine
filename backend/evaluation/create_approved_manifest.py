
import json
import csv
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Input files
METADATA_PATH = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata/wikipedia_pairs.jsonl"
)

REVIEW_CSV_PATH = (
    PROJECT_ROOT
    / "backend/evaluation/benchmark/corpus_review_report.csv"
)

# Output directory
OUTPUT_DIR = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata"
)

JSONL_OUTPUT = OUTPUT_DIR / "approved_corpus_manifest.jsonl"
CSV_OUTPUT = OUTPUT_DIR / "approved_corpus_manifest.csv"


def load_metadata():
    """Load Wikipedia article-pair metadata."""

    records = []

    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {error}"
                )

    return records


def load_reviews():
    """Load manual corpus review decisions."""

    reviews = {}

    with open(
        REVIEW_CSV_PATH,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "pair_id",
            "topic_id",
            "semantic_relevance",
            "final_decision",
            "reviewer_notes"
        }

        if not required_columns.issubset(reader.fieldnames or []):
            raise ValueError("Required review CSV columns are missing")

        for row in reader:

            pair_id = row["pair_id"]

            if pair_id in reviews:
                raise ValueError(
                    f"Duplicate review record: {pair_id}"
                )

            reviews[pair_id] = row

    return reviews


def build_manifest(metadata_records, reviews):
    """Combine metadata with approved manual review decisions."""

    metadata_by_id = {}

    for record in metadata_records:

        pair_id = record["pair_id"]

        if pair_id in metadata_by_id:
            raise ValueError(
                f"Duplicate metadata pair ID: {pair_id}"
            )

        metadata_by_id[pair_id] = record

    if set(metadata_by_id) != set(reviews):
        raise ValueError(
            "Metadata pair IDs and review CSV pair IDs do not match"
        )

    approved_records = []

    for pair_id, metadata in metadata_by_id.items():

        review = reviews[pair_id]

        decision = review["final_decision"].strip().upper()
        relevance = review["semantic_relevance"].strip().upper()

        if decision not in {"KEEP", "REMOVE"}:
            raise ValueError(
                f"Invalid or pending decision for {pair_id}: {decision}"
            )

        if decision == "REMOVE":
            continue

        english = metadata["english"]
        urdu = metadata["urdu"]

        english_path = PROJECT_ROOT / english["file"]
        urdu_path = PROJECT_ROOT / urdu["file"]

        # Verify original article files exist
        if not english_path.is_file():
            raise FileNotFoundError(
                f"English article not found: {english_path}"
            )

        if not urdu_path.is_file():
            raise FileNotFoundError(
                f"Urdu article not found: {urdu_path}"
            )

        approved_records.append({
            "pair_id": pair_id,
            "topic_id": metadata["topic_id"],
            "source": metadata["source"],

            "english": english,
            "urdu": urdu,

            "license": metadata.get("license", ""),
            "license_reference": metadata.get(
                "license_reference", ""
            ),

            "semantic_relevance": relevance,
            "final_decision": decision,
            "reviewer_notes": review["reviewer_notes"],

            "english_file_exists": True,
            "urdu_file_exists": True
        })

    return approved_records


def save_jsonl(records):
    """Save approved manifest in JSON Lines format."""

    with open(JSONL_OUTPUT, "w", encoding="utf-8") as file:

        for record in records:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )


def save_csv(records):
    """Save a flattened approved manifest in CSV format."""

    fieldnames = [
        "pair_id",
        "topic_id",
        "source",
        "english_title",
        "english_language",
        "english_file",
        "english_url",
        "english_page_id",
        "english_revision_id",
        "english_character_count",
        "urdu_title",
        "urdu_language",
        "urdu_file",
        "urdu_url",
        "urdu_page_id",
        "urdu_revision_id",
        "urdu_character_count",
        "semantic_relevance",
        "final_decision",
        "reviewer_notes",
        "license",
        "license_reference"
    ]

    with open(
        CSV_OUTPUT,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for record in records:

            english = record["english"]
            urdu = record["urdu"]

            writer.writerow({
                "pair_id": record["pair_id"],
                "topic_id": record["topic_id"],
                "source": record["source"],

                "english_title": english["title"],
                "english_language": english["language"],
                "english_file": english["file"],
                "english_url": english["url"],
                "english_page_id": english["page_id"],
                "english_revision_id": english["revision_id"],
                "english_character_count": english["character_count"],

                "urdu_title": urdu["title"],
                "urdu_language": urdu["language"],
                "urdu_file": urdu["file"],
                "urdu_url": urdu["url"],
                "urdu_page_id": urdu["page_id"],
                "urdu_revision_id": urdu["revision_id"],
                "urdu_character_count": urdu["character_count"],

                "semantic_relevance": record["semantic_relevance"],
                "final_decision": record["final_decision"],
                "reviewer_notes": record["reviewer_notes"],

                "license": record["license"],
                "license_reference": record["license_reference"]
            })


def main():

    print("=" * 60)
    print("APPROVED CORPUS MANIFEST GENERATION")
    print("=" * 60)

    if not METADATA_PATH.is_file():
        raise FileNotFoundError(METADATA_PATH)

    if not REVIEW_CSV_PATH.is_file():
        raise FileNotFoundError(REVIEW_CSV_PATH)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    metadata_records = load_metadata()
    reviews = load_reviews()

    print("Metadata records:", len(metadata_records))
    print("Review records:", len(reviews))

    approved_records = build_manifest(
        metadata_records,
        reviews
    )

    save_jsonl(approved_records)
    save_csv(approved_records)

    print("\nManifest generated successfully!")

    print("Approved pairs:", len(approved_records))
    print(
        "Excluded pairs:",
        len(metadata_records) - len(approved_records)
    )

    print(
        "RELEVANT:",
        sum(
            r["semantic_relevance"] == "RELEVANT"
            for r in approved_records
        )
    )

    print(
        "PARTIAL:",
        sum(
            r["semantic_relevance"] == "PARTIAL"
            for r in approved_records
        )
    )

    print("\nVerified article files:")

    print(
        "English:",
        sum(r["english_file_exists"] for r in approved_records)
    )

    print(
        "Urdu:",
        sum(r["urdu_file_exists"] for r in approved_records)
    )

    print("\nOutput files:")
    print(JSONL_OUTPUT)
    print(CSV_OUTPUT)

    print("\nStatus: PASS")
    print("=" * 60)


if __name__ == "__main__":
    main()
