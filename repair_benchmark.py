import csv
from pathlib import Path

source = Path(
    r"backend\data\corpus\metadata\bm25_20_query_benchmark_20261206.csv"
)

output = Path(
    r"backend\data\corpus\metadata\bm25_20_query_benchmark_repaired_20261206.csv"
)

repairs = {
    "U01": "سائنس میں سائنسی طریقہ کار کیا ہے؟",
    "U02": "توانائی کسے کہتے ہیں اور اس کی اقسام کیا ہیں؟",
    "U03": "تعلیم سے کیا مراد ہے؟",
    "U04": "تاریخ کا مطالعہ کیوں اہم ہے؟",
    "U05": "مصنوعی ذہانت کیا ہے؟",
    "C01": "کمپیوٹر کیا ہے اور پروگرام کیسے کام کرتے ہیں؟",
    "C02": "قابل تجدید توانائی کے ذرائع کون سے ہیں؟",
    "C03": "حیاتیات زندگی کا مطالعہ کیسے کرتی ہے؟",
}

if not source.exists():
    raise FileNotFoundError(source)

if output.exists():
    raise FileExistsError(
        f"Output already exists; refusing to overwrite: {output}"
    )

with source.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

if len(rows) != 20:
    raise ValueError(f"Expected 20 rows, found {len(rows)}")

for row in rows:
    if row["query_id"] in repairs:
        row["query"] = repairs[row["query_id"]]

    row["review_status"] = "NOT_EVALUATED"

with output.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "query_id",
            "category",
            "query",
            "query_language",
            "expected_target_language",
            "review_status",
    ])
    writer.writeheader()
    writer.writerows(rows)

# Independent integrity checks
with output.open("r", encoding="utf-8-sig", newline="") as f:
    verified = list(csv.DictReader(f))

assert len(verified) == 20
assert len({r["query_id"] for r in verified}) == 20
assert all("?" not in r["query"] for r in verified if r["query_id"] in repairs)
assert all(r["review_status"] == "NOT_EVALUATED" for r in verified)
assert all(r["query"] for r in verified)

print("REPAIRED BENCHMARK CREATED")
print("File:", output)
print("Total rows:", len(verified))
print("Restored Urdu rows:", len(repairs))
print("Original file preserved:", source.exists())
print("\nRESTORED QUERIES:")

for row in verified:
    if row["query_id"] in repairs:
        print(row["query_id"], ":", row["query"])

print("\nALL INTEGRITY CHECKS PASSED")
