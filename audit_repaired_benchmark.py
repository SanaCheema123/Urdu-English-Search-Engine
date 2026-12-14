import csv
from pathlib import Path
from collections import Counter

path = Path(
    r"backend\data\corpus\metadata\bm25_20_query_benchmark_repaired_20261206.csv"
)

with path.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

expected = {
    "R01": ("Roman Urdu", "Roman Urdu", "ur"),
    "R02": ("Roman Urdu", "Roman Urdu", "ur"),
    "R03": ("Roman Urdu", "Roman Urdu", "ur"),
    "R04": ("Roman Urdu", "Roman Urdu", "ur"),
    "R05": ("Roman Urdu", "Roman Urdu", "ur"),
    "U01": ("Urdu", "ur", "ur"),
    "U02": ("Urdu", "ur", "ur"),
    "U03": ("Urdu", "ur", "ur"),
    "U04": ("Urdu", "ur", "ur"),
    "U05": ("Urdu", "ur", "ur"),
    "E01": ("English", "en", "en"),
    "E02": ("English", "en", "en"),
    "E03": ("English", "en", "en"),
    "E04": ("English", "en", "en"),
    "E05": ("English", "en", "en"),
    "C01": ("Cross-lingual", "ur", "en"),
    "C02": ("Cross-lingual", "ur", "en"),
    "C03": ("Cross-lingual", "ur", "en"),
    "C04": ("Cross-lingual", "en", "ur"),
    "C05": ("Cross-lingual", "en", "ur"),
}

errors = []

if len(rows) != 20:
    errors.append(f"Expected 20 rows, found {len(rows)}")

if len({r["query_id"] for r in rows}) != 20:
    errors.append("Duplicate query IDs detected")

for row in rows:
    qid = row["query_id"]

    if qid not in expected:
        errors.append(f"Unexpected query ID: {qid}")
        continue

    category, language, target = expected[qid]

    if row["category"] != category:
        errors.append(f"{qid}: incorrect category")

    if row["query_language"] != language:
        errors.append(f"{qid}: incorrect query_language")

    if row["expected_target_language"] != target:
        errors.append(f"{qid}: incorrect target language")

    if not row["query"].strip():
        errors.append(f"{qid}: empty query")

    if qid in [f"U{i:02d}" for i in range(1, 6)] + [
        f"C{i:02d}" for i in range(1, 4)
    ]:
        if "?" in row["query"]:
            errors.append(f"{qid}: ASCII question-mark corruption remains")

        if not any("\u0600" <= ch <= "\u06FF" for ch in row["query"]):
            errors.append(f"{qid}: expected Urdu script not detected")

print("CATEGORY COUNTS:")
print(Counter(r["category"] for r in rows))

print("\nQUERY LANGUAGE COUNTS:")
print(Counter(r["query_language"] for r in rows))

print("\nTARGET LANGUAGE COUNTS:")
print(Counter(r["expected_target_language"] for r in rows))

print("\nAUDIT RESULT:")
if errors:
    for error in errors:
        print("FAIL:", error)
    raise SystemExit(1)

print("PASS — all 20 queries, categories and language labels verified.")
