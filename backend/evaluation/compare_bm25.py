
import json
import numpy as np

from backend.app.retrieval.search_service import SearchService


DB_PATH = "backend/data/search_engine.db"

evaluation_queries = [
    ("healthcare patient medical services", "healthcare.txt", "urdu"),
    ("صحت مریض طبی سہولیات", "healthcare.txt", "english"),

    ("online learning students education", "education.txt", "urdu"),
    ("آن لائن تعلیم طلبہ سیکھنے", "education.txt", "english"),

    ("modern agriculture crop production", "agriculture.txt", "urdu"),
    ("جدید زراعت فصلوں کی پیداوار", "agriculture.txt", "english"),

    ("climate change global warming", "climate_change.txt", "urdu"),
    ("موسمیاتی تبدیلی عالمی حدت", "climate_change.txt", "english"),
]

service = SearchService(DB_PATH)
indexed = service.refresh_index()

print("BM25 indexed chunks:", indexed)

recalls = []
precisions = []
reciprocal_ranks = []

# Store rankings for later Hybrid Search
bm25_rankings = {}

for query, relevant_name, relevant_language in evaluation_queries:

    results = service.search(query, top_k=5)

    # Save ranked results
    bm25_rankings[query] = [
        {
            "chunk_id": result["chunk_id"],
            "document_name": result["document_name"],
            "language": result["language"]
        }
        for result in results
    ]

    relevant_ranks = [
        rank
        for rank, result in enumerate(results, start=1)
        if (
            result["document_name"] == relevant_name
            and result["language"] == relevant_language
        )
    ]

    if relevant_ranks:
        rank = relevant_ranks[0]
        recalls.append(1)
        precisions.append(len(relevant_ranks) / 5)
        reciprocal_ranks.append(1 / rank)
    else:
        recalls.append(0)
        precisions.append(0)
        reciprocal_ranks.append(0)

    print("\nQuery:", query)

    for rank, result in enumerate(results, start=1):
        print(
            f"Rank {rank}:",
            result["document_name"],
            "| Language:", result["language"]
        )

print("\n========== BM25 CROSS-LINGUAL EVALUATION ==========")
print("Total queries:", len(evaluation_queries))
print("Recall@5:", round(np.mean(recalls), 4))
print("Precision@5:", round(np.mean(precisions), 4))
print("MRR:", round(np.mean(reciprocal_ranks), 4))
print("Success rate:", round(np.mean(recalls) * 100, 2), "%")

# Export rankings
output_path = "backend/evaluation/bm25_rankings.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(
        bm25_rankings,
        file,
        ensure_ascii=False,
        indent=4
    )

print("\nBM25 rankings saved to:", output_path)
