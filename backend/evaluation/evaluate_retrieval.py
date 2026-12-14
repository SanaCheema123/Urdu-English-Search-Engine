
import json
from pathlib import Path

from backend.app.retrieval.search_service import SearchService


PROJECT_ROOT = Path(__file__).resolve().parents[2]

QUERIES_FILE = (
    PROJECT_ROOT
    / "backend"
    / "evaluation"
    / "evaluation_queries.json"
)

DB_PATH = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "search_engine.db"
)


def calculate_recall_at_k(results, relevant_ids, k=5):
    retrieved_ids = {
        result["chunk_id"]
        for result in results[:k]
    }

    relevant_ids = set(relevant_ids)

    if not relevant_ids:
        return 0.0

    return len(retrieved_ids & relevant_ids) / len(relevant_ids)


def calculate_precision_at_k(results, relevant_ids, k=5):
    retrieved_ids = [
        result["chunk_id"]
        for result in results[:k]
    ]

    relevant_ids = set(relevant_ids)

    if not retrieved_ids:
        return 0.0

    relevant_count = sum(
        1 for chunk_id in retrieved_ids
        if chunk_id in relevant_ids
    )

    return relevant_count / k


def calculate_mrr(results, relevant_ids):
    relevant_ids = set(relevant_ids)

    for rank, result in enumerate(results, start=1):
        if result["chunk_id"] in relevant_ids:
            return 1.0 / rank

    return 0.0


def main():
    with open(QUERIES_FILE, "r", encoding="utf-8-sig") as file:
        evaluation_queries = json.load(file)

    search_service = SearchService(str(DB_PATH))
    indexed_count = search_service.refresh_index()

    print("BM25 Evaluation")
    print("Indexed chunks:", indexed_count)
    print("=" * 60)

    all_recalls = []
    all_precisions = []
    all_mrrs = []

    for item in evaluation_queries:
        query = item["query"]
        relevant_ids = item["relevant_chunk_ids"]

        results = search_service.search(query, top_k=4)

        recall = calculate_recall_at_k(
            results, relevant_ids, k=4
        )

        precision = calculate_precision_at_k(
            results, relevant_ids, k=4
        )

        mrr = calculate_mrr(results, relevant_ids)

        all_recalls.append(recall)
        all_precisions.append(precision)
        all_mrrs.append(mrr)

        print(f"\nQuery ID: {item['query_id']}")
        print("Language:", item["query_language"])
        print("Query:", query)
        print("Relevant:", relevant_ids)

        for rank, result in enumerate(results, start=1):
            print(
                f"  Rank {rank}: {result['document_name']} "
                f"| Score: {result['score']:.4f}"
            )

        print(f"Recall@4: {recall:.4f}")
        print(f"Precision@4: {precision:.4f}")
        print(f"MRR: {mrr:.4f}")

    print("\n" + "=" * 60)
    print("FINAL BM25 RESULTS")

    print(
        "Average Recall@4:",
        round(sum(all_recalls) / len(all_recalls), 4)
    )

    print(
        "Average Precision@4:",
        round(sum(all_precisions) / len(all_precisions), 4)
    )

    print(
        "Mean Reciprocal Rank:",
        round(sum(all_mrrs) / len(all_mrrs), 4)
    )


if __name__ == "__main__":
    main()
