
import csv
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.document_processing.text_normalizer import normalize_text


EN_DIR = PROJECT_ROOT / "backend/data/corpus/processed/en"
UR_DIR = PROJECT_ROOT / "backend/data/corpus/processed/ur"

REPORT = (
    PROJECT_ROOT
    / "backend/data/corpus/metadata/processing_report.csv"
)


def main():

    errors = []

    english_files = list(EN_DIR.glob("*.txt"))
    urdu_files = list(UR_DIR.glob("*.txt"))

    all_files = english_files + urdu_files

    print("=" * 60)
    print("PROCESSED CORPUS VERIFICATION")
    print("=" * 60)

    # Check file counts
    if len(english_files) != 12:
        errors.append(
            f"Expected 12 English files, found {len(english_files)}"
        )

    if len(urdu_files) != 12:
        errors.append(
            f"Expected 12 Urdu files, found {len(urdu_files)}"
        )

    # Check file content and idempotency
    for file_path in all_files:

        try:
            text = file_path.read_text(encoding="utf-8")

            if not text.strip():
                errors.append(f"Empty file: {file_path.name}")
                continue

            if normalize_text(text) != text:
                errors.append(
                    f"Normalization is not idempotent: {file_path.name}"
                )

        except Exception as error:
            errors.append(
                f"Cannot read {file_path.name}: {error}"
            )

    # Check matching English and Urdu pair filenames
    english_names = {file.stem for file in english_files}
    urdu_names = {file.stem for file in urdu_files}

    if english_names != urdu_names:
        errors.append(
            "English and Urdu article filenames do not match"
        )

    # Verify processing report
    if not REPORT.is_file():
        errors.append("Processing report is missing")

    else:
        with open(
            REPORT,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            rows = list(csv.DictReader(file))

        if len(rows) != 24:
            errors.append(
                f"Expected 24 report records, found {len(rows)}"
            )

        failed = [
            row for row in rows
            if row["status"] != "SUCCESS"
        ]

        if failed:
            errors.append(
                f"{len(failed)} unsuccessful report records"
            )

    print("\nEnglish files:", len(english_files))
    print("Urdu files:", len(urdu_files))
    print("Total processed files:", len(all_files))

    print("Matching pair filenames:",
          english_names == urdu_names)

    print("Processing report records:",
          len(rows) if REPORT.is_file() else 0)

    print("Verification errors:", len(errors))

    if errors:
        for error in errors:
            print("ERROR:", error)

        print("\nSTATUS: FAIL")

    else:
        print("\nSTATUS: PASS")

    print("=" * 60)


if __name__ == "__main__":
    main()
