
import csv
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CORPUS_DIR = PROJECT_ROOT / "backend" / "data" / "corpus"

METADATA_FILE = (
    CORPUS_DIR / "metadata" / "wikipedia_pairs.jsonl"
)

OUTPUT_DIR = PROJECT_ROOT / "backend" / "evaluation" / "benchmark"

OUTPUT_FILE = OUTPUT_DIR / "corpus_review_report.csv"

MIN_CHARACTERS = 5000


def load_metadata():

    if not METADATA_FILE.exists():
        raise FileNotFoundError(
            f"Metadata file not found: {METADATA_FILE}"
        )

    records = []

    with METADATA_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def inspect_article(article):

    file_path = PROJECT_ROOT / article["file"]

    if not file_path.exists():
        return {
            "title": article["title"],
            "characters": 0,
            "status": "MISSING",
        }

    text = file_path.read_text(encoding="utf-8").strip()

    actual_count = len(text)

    if actual_count != article["character_count"]:
        status = "COUNT_MISMATCH"

    elif actual_count < MIN_CHARACTERS:
        status = "NEEDS_MANUAL_REVIEW"

    else:
        status = "PRELIMINARY_PASS"

    return {
        "title": article["title"],
        "characters": actual_count,
        "status": status,
    }


def create_report(records):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "pair_id",
        "topic_id",
        "english_title",
        "english_characters",
        "english_status",
        "urdu_title",
        "urdu_characters",
        "urdu_status",
        "semantic_relevance",
        "final_decision",
        "reviewer_notes",
    ]

    with OUTPUT_FILE.open(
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

            english = inspect_article(record["english"])
            urdu = inspect_article(record["urdu"])

            writer.writerow({
                "pair_id": record["pair_id"],
                "topic_id": record["topic_id"],

                "english_title": english["title"],
                "english_characters": english["characters"],
                "english_status": english["status"],

                "urdu_title": urdu["title"],
                "urdu_characters": urdu["characters"],
                "urdu_status": urdu["status"],

                "semantic_relevance": "NOT_REVIEWED",
                "final_decision": "PENDING_REVIEW",
                "reviewer_notes": "",
            })


def main():

    print("=" * 65)
    print("CORPUS PAIR-LEVEL REVIEW REPORT")
    print("=" * 65)

    records = load_metadata()

    create_report(records)

    print("Total topic pairs:", len(records))
    print("Total articles:", len(records) * 2)
    print("Minimum character threshold:", MIN_CHARACTERS)

    print("\nReport created successfully!")
    print("Output:", OUTPUT_FILE)

    print("\nNext action:")
    print("Open the CSV file in Excel.")
    print("Manually review semantic relevance and final decisions.")


if __name__ == "__main__":
    main()
