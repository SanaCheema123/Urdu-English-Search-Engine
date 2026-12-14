
import json
from pathlib import Path
from collections import Counter


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNK_DIR = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "corpus"
    / "chunks"
)

ENGLISH_FILE = CHUNK_DIR / "english_chunks.jsonl"
URDU_FILE = CHUNK_DIR / "urdu_chunks.jsonl"
ALL_FILE = CHUNK_DIR / "all_chunks.jsonl"

CHUNK_SIZE = 200
OVERLAP = 40

EXPECTED_ENGLISH = 617
EXPECTED_URDU = 188
EXPECTED_TOTAL = 805


# ============================================================
# READ JSONL FILE
# ============================================================

def read_jsonl(file_path):

    if not file_path.is_file():

        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    records = []

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        for line_number, line in enumerate(file, start=1):

            if not line.strip():
                continue

            try:

                record = json.loads(line)

                records.append(record)

            except json.JSONDecodeError as error:

                raise ValueError(
                    f"Invalid JSON in {file_path.name}, "
                    f"line {line_number}: {error}"
                )

    return records


# ============================================================
# VERIFY EXPECTED COUNTS
# ============================================================

def verify_counts(english, urdu, all_chunks, errors):

    if len(english) != EXPECTED_ENGLISH:

        errors.append(
            f"Expected {EXPECTED_ENGLISH} English chunks, "
            f"found {len(english)}"
        )

    if len(urdu) != EXPECTED_URDU:

        errors.append(
            f"Expected {EXPECTED_URDU} Urdu chunks, "
            f"found {len(urdu)}"
        )

    if len(all_chunks) != EXPECTED_TOTAL:

        errors.append(
            f"Expected {EXPECTED_TOTAL} total chunks, "
            f"found {len(all_chunks)}"
        )


# ============================================================
# VERIFY COMBINED FILE
# ============================================================

def verify_combined_file(english, urdu, all_chunks, errors):

    separate_ids = {
        record.get("chunk_id")
        for record in english + urdu
    }

    combined_ids = {
        record.get("chunk_id")
        for record in all_chunks
    }

    if separate_ids != combined_ids:

        errors.append(
            "Combined file does not match separate files"
        )


# ============================================================
# VERIFY UNIQUE CHUNK IDS
# ============================================================

def verify_unique_ids(all_chunks, errors):

    chunk_ids = [
        record.get("chunk_id")
        for record in all_chunks
    ]

    counts = Counter(chunk_ids)

    duplicates = [
        chunk_id
        for chunk_id, count in counts.items()
        if count > 1
    ]

    missing_ids = [
        index
        for index, chunk_id in enumerate(chunk_ids)
        if not chunk_id
    ]

    if duplicates:

        errors.append(
            f"Duplicate chunk IDs: {duplicates[:5]}"
        )

    if missing_ids:

        errors.append(
            f"Missing chunk IDs at records: {missing_ids[:5]}"
        )

    return len(set(chunk_ids)), len(duplicates)


# ============================================================
# VERIFY CHUNK CONTENT AND METADATA
# ============================================================

def verify_content(all_chunks, errors):

    required_fields = [

        "chunk_id",
        "pair_id",
        "topic_id",
        "language",
        "document_title",
        "source_url",
        "page_id",
        "revision_id",
        "text",
        "chunk_index",
        "word_count"

    ]

    empty_chunks = 0
    oversized_chunks = 0

    for record in all_chunks:

        chunk_id = record.get(
            "chunk_id",
            "UNKNOWN"
        )

        # Required metadata
        for field in required_fields:

            if field not in record or record[field] is None:

                errors.append(
                    f"Missing {field}: {chunk_id}"
                )

        # Text validation
        text = record.get("text", "")

        if not isinstance(text, str) or not text.strip():

            empty_chunks += 1

            errors.append(
                f"Empty or invalid chunk: {chunk_id}"
            )

            continue

        words = text.split()

        if len(words) > CHUNK_SIZE:

            oversized_chunks += 1

            errors.append(
                f"Chunk exceeds {CHUNK_SIZE} words: {chunk_id}"
            )

        if record.get("word_count") != len(words):

            errors.append(
                f"Incorrect word count: {chunk_id}"
            )

        # Source URL validation
        source_url = record.get("source_url", "")

        if not isinstance(source_url, str) or not source_url.startswith("https://"):

            errors.append(
                f"Invalid source URL: {chunk_id}"
            )

        # Language validation
        if record.get("language") not in ("en", "ur"):

            errors.append(
                f"Invalid language label: {chunk_id}"
            )

    return empty_chunks, oversized_chunks


# ============================================================
# VERIFY LANGUAGE FILES
# ============================================================

def verify_language_labels(english, urdu, errors):

    for record in english:

        if record.get("language") != "en":

            errors.append(
                f"Incorrect language in English file: "
                f"{record.get('chunk_id')}"
            )

    for record in urdu:

        if record.get("language") != "ur":

            errors.append(
                f"Incorrect language in Urdu file: "
                f"{record.get('chunk_id')}"
            )


# ============================================================
# VERIFY OVERLAP
# ============================================================

def find_overlap(previous_words, current_words):

    max_overlap = min(
        OVERLAP,
        len(previous_words),
        len(current_words)
    )

    for size in range(max_overlap, 0, -1):

        if previous_words[-size:] == current_words[:size]:

            return size

    return 0


def verify_overlap(all_chunks, errors):

    grouped = {}

    for record in all_chunks:

        key = (
            record.get("pair_id"),
            record.get("language")
        )

        grouped.setdefault(key, []).append(record)

    overlap_checks = 0

    for key, records in grouped.items():

        records.sort(
            key=lambda item: item["chunk_index"]
        )

        # Verify sequential indexes
        for expected_index, record in enumerate(records):

            if record["chunk_index"] != expected_index:

                errors.append(
                    f"Non-sequential chunk index in {key}: "
                    f"expected {expected_index}, "
                    f"found {record['chunk_index']}"
                )

        # Verify consecutive chunk overlap
        for previous, current in zip(
            records,
            records[1:]
        ):

            previous_words = previous["text"].split()
            current_words = current["text"].split()

            actual_overlap = find_overlap(
                previous_words,
                current_words
            )

            # A short final chunk may contain fewer than 40 words.
            # Its complete contents should overlap with the previous chunk.
            expected_overlap = min(
                OVERLAP,
                len(current_words)
            )

            if actual_overlap != expected_overlap:

                errors.append(

                    f"Incorrect overlap in {key}: "
                    f"expected {expected_overlap}, "
                    f"found {actual_overlap}"

                )

            else:

                overlap_checks += 1

    return len(grouped), overlap_checks


# ============================================================
# MAIN VERIFICATION
# ============================================================

def main():

    errors = []

    print("=" * 60)
    print("INDEPENDENT CHUNK VERIFICATION")
    print("=" * 60)

    # Read files
    english = read_jsonl(ENGLISH_FILE)
    urdu = read_jsonl(URDU_FILE)
    all_chunks = read_jsonl(ALL_FILE)

    # Run checks
    verify_counts(
        english,
        urdu,
        all_chunks,
        errors
    )

    verify_combined_file(
        english,
        urdu,
        all_chunks,
        errors
    )

    unique_ids, duplicate_count = verify_unique_ids(
        all_chunks,
        errors
    )

    empty_chunks, oversized_chunks = verify_content(
        all_chunks,
        errors
    )

    verify_language_labels(
        english,
        urdu,
        errors
    )

    article_groups, overlap_checks = verify_overlap(
        all_chunks,
        errors
    )

    # Final summary
    print("\nEnglish chunks:", len(english))

    print("Urdu chunks:", len(urdu))

    print("Total chunks:", len(all_chunks))

    print("Unique IDs:", unique_ids)

    print("Duplicate IDs:", duplicate_count)

    print("Empty chunks:", empty_chunks)

    print("Oversized chunks:", oversized_chunks)

    print("Article-language groups:", article_groups)

    print("Verified overlap boundaries:", overlap_checks)

    print("Verification errors:", len(errors))

    if errors:

        print("\nERROR DETAILS:")

        for error in errors[:20]:

            print("-", error)

        print("\nSTATUS: FAIL")

    else:

        print("\nAll checks passed.")

        print("STATUS: PASS")

    print("=" * 60)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:

        main()

    except Exception as error:

        print("\nVERIFICATION FAILED")

        print("Error:", error)

        raise
