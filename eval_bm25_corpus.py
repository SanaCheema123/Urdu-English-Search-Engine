
import csv
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi

from backend.app.retrieval.bm25_search import BM25Search


# --------------------------------------------------
# 1. LOAD ACTUAL CORPUS
# --------------------------------------------------

corpus_path = Path(
    "backend/data/corpus/chunks/all_chunks.jsonl"
)

with corpus_path.open("r", encoding="utf-8") as file:
    raw_chunks = [
        json.loads(line)
        for line in file
        if line.strip()
    ]

documents = []

for chunk in raw_chunks:
    documents.append({
        "chunk_id": chunk["chunk_id"],
        "document_name": chunk["document_title"],
        "language": chunk["language"],
        "text": chunk["text"]
    })


# --------------------------------------------------
# 2. BUILD ORIGINAL BM25 INDEX
# --------------------------------------------------

def tokenize(text):
    return re.findall(
        r"[A-Za-z0-9_]+|[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]+",
        text.lower()
    )


original_corpus_tokens = [
    tokenize(doc["text"])
    for doc in documents
]

original_bm25 = BM25Okapi(original_corpus_tokens)


# --------------------------------------------------
# 3. BUILD EXPANDED BM25 INDEX
# --------------------------------------------------

expanded_search = BM25Search()
expanded_search.fit(documents)


print("=" * 70)
print("ORIGINAL BM25 VS EXPANDED BM25")
print("=" * 70)

print("Total indexed chunks:", len(documents))
print(
    "Unique chunk IDs:",
    len({doc["chunk_id"] for doc in documents})
)


# --------------------------------------------------
# 4. EVALUATION QUERIES
# --------------------------------------------------

queries = [
    "masnooi zehanat kya hai",
    "ilm hasil karna kyun zaroori hai",
    "computer kaise kaam karta hai",
    "kheti aur zaraat mein kya farq hai"
]


# --------------------------------------------------
# 5. RUN CONTROLLED COMPARISON
# --------------------------------------------------

output_rows = []

for query in queries:

    print("\n" + "=" * 70)
    print("QUERY:", query)
    print("=" * 70)

    variants = expanded_search.get_query_variants(query)

    print("\nQUERY VARIANTS:")
    for variant in variants:
        print("-", variant)

    # ORIGINAL BM25: original query only
    original_tokens = tokenize(query)
    original_scores = original_bm25.get_scores(original_tokens)

    original_ranked_indices = sorted(
        range(len(original_scores)),
        key=lambda i: (-original_scores[i], documents[i]["chunk_id"])
    )

    original_results = []

    for index in original_ranked_indices:
        score = float(original_scores[index])

        if score <= 0:
            break

        result = documents[index].copy()
        result["score"] = score
        original_results.append(result)

        if len(original_results) == 5:
            break

    # EXPANDED BM25: original + English + Urdu variants
    expanded_results = expanded_search.search(
        query,
        top_k=5
    )

    original_ids = {
        result["chunk_id"]
        for result in original_results
    }

    expanded_ids = {
        result["chunk_id"]
        for result in expanded_results
    }

    overlap = original_ids.intersection(expanded_ids)

    print("\n--- ORIGINAL BM25 TOP 5 ---")

    for rank, result in enumerate(original_results, start=1):
        print(
            f"{rank}. {result['document_name']} "
            f"| {result['language']} "
            f"| Score: {result['score']:.4f}"
        )
        print("   Chunk:", result["chunk_id"])

        output_rows.append({
            "query": query,
            "method": "Original BM25",
            "rank": rank,
            "document": result["document_name"],
            "language": result["language"],
            "chunk_id": result["chunk_id"],
            "score": round(result["score"], 6)
        })

    print("\n--- EXPANDED BM25 TOP 5 ---")

    for rank, result in enumerate(expanded_results, start=1):
        print(
            f"{rank}. {result['document_name']} "
            f"| {result['language']} "
            f"| Score: {result['score']:.4f}"
        )
        print("   Chunk:", result["chunk_id"])

        output_rows.append({
            "query": query,
            "method": "Expanded BM25",
            "rank": rank,
            "document": result["document_name"],
            "language": result["language"],
            "chunk_id": result["chunk_id"],
            "score": round(result["score"], 6)
        })

    print("\n--- COMPARISON ---")
    print("Original results:", len(original_results))
    print("Expanded results:", len(expanded_results))
    print("Common Top-5 chunks:", len(overlap))
    print("Original-only chunks:", len(original_ids - expanded_ids))
    print("Expanded-only chunks:", len(expanded_ids - original_ids))

    if len(expanded_ids) != len(expanded_results):
        print("WARNING: Duplicate chunk IDs in expanded results!")
    else:
        print("Expanded duplicate check: PASS")


# --------------------------------------------------
# 6. SAVE RESULTS
# --------------------------------------------------

output_path = Path(
    "backend/data/corpus/metadata/"
    "bm25_original_vs_expanded_comparison.csv"
)

output_path.parent.mkdir(parents=True, exist_ok=True)

fieldnames = [
    "query",
    "method",
    "rank",
    "document",
    "language",
    "chunk_id",
    "score"
]

with output_path.open(
    "w",
    newline="",
    encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(output_rows)


print("\n" + "=" * 70)
print("COMPARISON COMPLETED")
print("=" * 70)
print("Total result rows:", len(output_rows))
print("Saved CSV:", output_path)
