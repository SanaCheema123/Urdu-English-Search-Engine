
import json
from pathlib import Path
from collections import Counter


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MANIFEST_PATH = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata/approved_corpus_manifest.jsonl"
)


def load_manifest():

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


def verify_manifest(records):

    errors = []

    pair_ids = [
        record["pair_id"]
        for record in records
    ]

    if len(pair_ids) != len(set(pair_ids)):
        errors.append("Duplicate pair IDs detected")

    if len(records) != 12:
        errors.append(
            f"Expected 12 approved pairs, found {len(records)}"
        )

    english_paths = []
    urdu_paths = []

    total_english_chars = 0
    total_urdu_chars = 0

    for record in records:

        pair_id = record["pair_id"]

        english = record["english"]
        urdu = record["urdu"]

        english_path = PROJECT_ROOT / english["file"]
        urdu_path = PROJECT_ROOT / urdu["file"]

        english_paths.append(str(english_path.resolve()))
        urdu_paths.append(str(urdu_path.resolve()))

        # Check languages
        if english["language"] != "en":
            errors.append(
                f"{pair_id}: English language code is incorrect"
            )

        if urdu["language"] != "ur":
            errors.append(
                f"{pair_id}: Urdu language code is incorrect"
            )

        # Check file existence
        if not english_path.is_file():
            errors.append(
                f"{pair_id}: English file missing"
            )

        if not urdu_path.is_file():
            errors.append(
                f"{pair_id}: Urdu file missing"
            )

        # Check article content
        if english_path.is_file():

            english_text = english_path.read_text(
                encoding="utf-8"
            )

            if not english_text.strip():
                errors.append(
                    f"{pair_id}: English article is empty"
                )

            total_english_chars += len(english_text)

        if urdu_path.is_file():

            urdu_text = urdu_path.read_text(
                encoding="utf-8"
            )

            if not urdu_text.strip():
                errors.append(
                    f"{pair_id}: Urdu article is empty"
                )

            total_urdu_chars += len(urdu_text)

    # Check duplicate paths
    if len(english_paths) != len(set(english_paths)):
        errors.append("Duplicate English file paths detected")

    if len(urdu_paths) != len(set(urdu_paths)):
        errors.append("Duplicate Urdu file paths detected")

    # Excluded pair must not be present
    if "wiki_solar_energy" in pair_ids:
        errors.append(
            "Excluded Solar Energy pair found in approved manifest"
        )

    return {
        "errors": errors,
        "total_pairs": len(records),
        "english_files": len(english_paths),
        "urdu_files": len(urdu_paths),
        "total_english_chars": total_english_chars,
        "total_urdu_chars": total_urdu_chars,
        "relevant": sum(
            r["semantic_relevance"] == "RELEVANT"
            for r in records
        ),
        "partial": sum(
            r["semantic_relevance"] == "PARTIAL"
            for r in records
        )
    }


def main():

    print("=" * 60)
    print("APPROVED CORPUS INTEGRITY VERIFICATION")
    print("=" * 60)

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(MANIFEST_PATH)

    records = load_manifest()

    result = verify_manifest(records)

    print("\nTotal approved pairs:", result["total_pairs"])
    print("English files:", result["english_files"])
    print("Urdu files:", result["urdu_files"])

    print("\nSemantic relevance:")
    print("RELEVANT:", result["relevant"])
    print("PARTIAL:", result["partial"])

    print("\nTotal English characters:",
          result["total_english_chars"])

    print("Total Urdu characters:",
          result["total_urdu_chars"])

    print("\nVerification errors:", len(result["errors"]))

    if result["errors"]:

        for error in result["errors"]:
            print("ERROR:", error)

        print("\nSTATUS: FAIL")

    else:
        print("\nSTATUS: PASS")

    print("=" * 60)


if __name__ == "__main__":
    main()
