
import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = PROJECT_ROOT / "backend" / "data" / "corpus"

METADATA_FILE = (
    CORPUS_DIR / "metadata" / "wikipedia_pairs.jsonl"
)

MIN_CHARACTERS = 5000
SAMPLE_LENGTH = 250


def clean_for_inspection(text):

    text = re.sub(r"\[\d+\]", "", text)
    text = re.sub(r"={2,}\s*(.*?)\s*={2,}", r"\1", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def inspect_article(article, language):

    file_path = PROJECT_ROOT / article["file"]

    if not file_path.exists():
        return {
            "status": "MISSING FILE",
            "title": article["title"]
        }

    raw_text = file_path.read_text(encoding="utf-8").strip()
    sample = clean_for_inspection(raw_text)[:SAMPLE_LENGTH]

    actual_count = len(raw_text)
    metadata_count = article["character_count"]

    if actual_count != metadata_count:
        status = "COUNT MISMATCH"
    elif actual_count < MIN_CHARACTERS:
        status = "BELOW MINIMUM"
    else:
        status = "PASS - NEEDS MANUAL REVIEW"

    return {
        "status": status,
        "title": article["title"],
        "language": language,
        "characters": actual_count,
        "sample": sample
    }


def main():

    if not METADATA_FILE.exists():
        print("ERROR: Metadata file not found.")
        return

    records = [
        json.loads(line)
        for line in METADATA_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]

    print("=" * 75)
    print("WIKIPEDIA CORPUS QUALITY INSPECTION")
    print("=" * 75)

    passed = 0
    issues = 0

    for index, record in enumerate(records, start=1):

        print("\n" + "=" * 75)
        print(
            f"PAIR {index}/{len(records)}: "
            f"{record['topic_id']}"
        )
        print("=" * 75)

        for language in ["english", "urdu"]:

            result = inspect_article(
                record[language],
                language
            )

            print("\nLanguage:", language.upper())
            print("Title:", result["title"])
            print("Characters:", result.get("characters", "N/A"))
            print("Status:", result["status"])

            if "sample" in result:
                print("Content sample:")
                print(result["sample"])

            if result["status"] == "PASS - NEEDS MANUAL REVIEW":
                passed += 1
            else:
                issues += 1

    print("\n" + "=" * 75)
    print("INSPECTION SUMMARY")
    print("=" * 75)
    print("Total article pairs:", len(records))
    print("Total articles:", len(records) * 2)
    print("Passed preliminary checks:", passed)
    print("Issues requiring attention:", issues)

    print(
        "\nNote: PASS means the file passed basic checks. "
        "It does not prove semantic equivalence or article quality."
    )


if __name__ == "__main__":
    main()
