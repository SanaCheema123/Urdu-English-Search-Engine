
import csv
import json
from pathlib import Path
from collections import defaultdict


# --------------------------------------------------
# 1. INPUT FILES
# --------------------------------------------------

comparison_path = Path(
    "backend/data/corpus/metadata/"
    "bm25_original_vs_expanded_comparison.csv"
)

corpus_path = Path(
    "backend/data/corpus/chunks/all_chunks.jsonl"
)

output_path = Path(
    "backend/data/corpus/metadata/"
    "bm25_relevance_review.csv"
)


# --------------------------------------------------
# 2. LOAD COMPARISON RESULTS
# --------------------------------------------------

with comparison_path.open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    comparison_rows = list(csv.DictReader(file))


# --------------------------------------------------
# 3. LOAD CORPUS TEXT
# --------------------------------------------------

chunk_lookup = {}

with corpus_path.open("r", encoding="utf-8") as file:
    for line in file:
        if not line.strip():
            continue

        chunk = json.loads(line)
        chunk_lookup[chunk["chunk_id"]] = chunk


# --------------------------------------------------
# 4. MERGE DUPLICATE QUERY-CHUNK PAIRS
# --------------------------------------------------

grouped = defaultdict(list)

for row in comparison_rows:
    key = (row["query"], row["chunk_id"])
    grouped[key].append(row)


review_rows = []

for (query, chunk_id), rows in grouped.items():

    chunk = chunk_lookup.get(chunk_id)

    if chunk is None:
        raise ValueError(
            f"Chunk not found in corpus: {chunk_id}"
        )

    methods = sorted({
        row["method"] for row in rows
    })

    rankings = []

    for row in rows:
        rankings.append(
            f'{row["method"]}: Rank {row["rank"]}'
        )

    review_rows.append({
        "query": query,
        "chunk_id": chunk_id,
        "document": chunk["document_title"],
        "language": chunk["language"],
        "methods_and_ranks": " | ".join(rankings),
        "relevance_grade": "",
        "review_status": "PENDING",
        "reviewer_note": "",
        "text": chunk["text"]
    })


# --------------------------------------------------
# 5. SAVE REVIEW FILE
# --------------------------------------------------

fieldnames = [
    "query",
    "chunk_id",
    "document",
    "language",
    "methods_and_ranks",
    "relevance_grade",
    "review_status",
    "reviewer_note",
    "text"
]

review_rows.sort(
    key=lambda row: (
        row["query"],
        row["document"],
        row["chunk_id"]
    )
)

with output_path.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(review_rows)


# --------------------------------------------------
# 6. VALIDATION
# --------------------------------------------------

print("=" * 65)
print("BM25 RELEVANCE REVIEW FILE")
print("=" * 65)

print("Comparison rows:", len(comparison_rows))
print("Unique query-chunk pairs:", len(review_rows))
print("Corpus chunks available:", len(chunk_lookup))

print(
    "Missing chunk text:",
    sum(
        1 for row in review_rows
        if not row["text"].strip()
    )
)

print(
    "Pending judgments:",
    sum(
        1 for row in review_rows
        if row["review_status"] == "PENDING"
    )
)

print("\nQuery-wise candidate counts:")

query_counts = defaultdict(int)

for row in review_rows:
    query_counts[row["query"]] += 1

for query, count in query_counts.items():
    print(f"{query}: {count}")

print("\nSaved file:", output_path)
print("=" * 65)
print("REVIEW FILE PREPARATION COMPLETED")
print("=" * 65)
