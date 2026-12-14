import csv
import hashlib
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
COMPARISON_CSV = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_original_vs_expanded_comparison.csv"
REVIEW_CSV = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_relevance_review.csv"
OUTPUT_CSV = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_relevance_metrics.csv"
EVALUATION_QUERIES = [
    "masnooi zehanat kya hai",
    "ilm hasil karna kyun zaroori hai",
    "computer kaise kaam karta hai",
    "kheti aur zaraat mein kya farq hai",
]
EVALUATION_METHODS = ["Original BM25", "Expanded BM25"]


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_output(rows):
    if OUTPUT_CSV.exists():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = OUTPUT_CSV.with_name(
            f"bm25_relevance_metrics_{timestamp}.csv"
        )
    else:
        output_path = OUTPUT_CSV

    fieldnames = [
        "query",
        "method",
        "precision_at_5",
        "recall_at_5",
        "mrr",
        "ndcg_at_10",
        "judged_relevant_candidates",
        "retrieved_relevant_count",
        "unjudged_retrieved_results",
        "unjudged_handling",
    ]

    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return output_path


def ndcg(grades, ideal_grades):
    dcg = sum((2 ** grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(grades, start=1))
    idcg = sum((2 ** grade - 1) / math.log2(rank + 1) for rank, grade in enumerate(ideal_grades, start=1))
    return dcg / idcg if idcg else 0.0


def main():
    comparison_hash_before = file_sha256(COMPARISON_CSV)
    review_hash_before = file_sha256(REVIEW_CSV)

    review_rows = load_csv(REVIEW_CSV)
    comparison_rows = load_csv(COMPARISON_CSV)

    validation_errors = []
    if len(review_rows) != 25:
        validation_errors.append(
            f"Expected exactly 25 reviewed judgment rows, found {len(review_rows)}"
        )
    if any(row.get("review_status") != "REVIEWED" for row in review_rows):
        validation_errors.append("One or more rows do not have review_status=REVIEWED")

    invalid_grades = [
        row.get("relevance_grade")
        for row in review_rows
        if row.get("relevance_grade") not in {"0", "1", "2"}
    ]
    if invalid_grades:
        validation_errors.append(
            f"Invalid relevance grades found: {sorted(set(invalid_grades), key=str)}"
        )

    judgments = {}
    duplicate_pairs = set()
    for row in review_rows:
        key = (row["query"], row["chunk_id"])
        if key in judgments:
            duplicate_pairs.add(key)
        judgments[key] = int(row["relevance_grade"])
    if duplicate_pairs:
        validation_errors.append(
            f"Duplicate (query, chunk_id) pairs found: {len(duplicate_pairs)}"
        )

    if validation_errors:
        print("Validation FAILED:")
        for error in validation_errors:
            print(f"- {error}")
        raise SystemExit(1)

    print("Validation PASSED:")
    print("- Exactly 25 reviewed judgment rows")
    print("- All review_status values are REVIEWED")
    print("- All relevance_grade values are 0, 1, or 2")
    print("- (query, chunk_id) judgment pairs are unique")

    results_by_method = defaultdict(lambda: defaultdict(list))
    unjudged_by_method = {method: 0 for method in EVALUATION_METHODS}

    for row in comparison_rows:
        key = (row["query"], row["chunk_id"])
        method = row["method"]
        rank = int(row["rank"])
        if method in EVALUATION_METHODS and row["query"] in EVALUATION_QUERIES:
            results_by_method[method][row["query"]].append((rank, key))

    metrics_rows = []

    for method in EVALUATION_METHODS:
        query_metrics = []
        for query in EVALUATION_QUERIES:
            ranked = sorted(
                results_by_method[method].get(query, []),
                key=lambda item: item[0],
            )
            top5 = ranked[:5]
            top10 = ranked[:10]

            unjudged_count = sum(
                1 for _, key in ranked if key not in judgments
            )
            unjudged_by_method[method] += unjudged_count

            graded_top10 = [judgments.get(key, 0) for _, key in top10]
            judged_relevant_candidates = sum(
                1
                for (judged_query, _), grade in judgments.items()
                if judged_query == query and grade > 0
            )
            retrieved_relevant = sum(
                1
                for _, key in top5
                if key in judgments and judgments[key] > 0
            )

            precision = retrieved_relevant / 5.0
            if judged_relevant_candidates == 0:
                recall = None
            else:
                recall = retrieved_relevant / judged_relevant_candidates

            mrr = 0.0
            for rank, key in ranked:
                if key in judgments and judgments[key] > 0:
                    mrr = 1.0 / rank
                    break

            candidate_grades = [
                grade
                for (judged_query, _), grade in judgments.items()
                if judged_query == query
            ]
            ideal_grades = sorted(candidate_grades, reverse=True)[:10]
            ndcg_value = ndcg(graded_top10, ideal_grades)

            metric_row = {
                "query": query,
                "method": method,
                "precision_at_5": f"{precision:.6f}",
                "recall_at_5": "undefined" if recall is None else f"{recall:.6f}",
                "mrr": f"{mrr:.6f}",
                "ndcg_at_10": f"{ndcg_value:.6f}",
                "judged_relevant_candidates": judged_relevant_candidates,
                "retrieved_relevant_count": retrieved_relevant,
                "unjudged_retrieved_results": unjudged_count,
                "unjudged_handling": (
                    "Excluded from relevance counts; unjudged gain treated as 0"
                    if unjudged_count
                    else "None"
                ),
            }
            metrics_rows.append(metric_row)
            query_metrics.append((precision, recall if recall is not None else 0.0, mrr, ndcg_value))

        precision_macro = sum(item[0] for item in query_metrics) / len(query_metrics)
        recall_macro = sum(item[1] for item in query_metrics) / len(query_metrics)
        mrr_macro = sum(item[2] for item in query_metrics) / len(query_metrics)
        ndcg_macro = sum(item[3] for item in query_metrics) / len(query_metrics)

        print(f"\nMethod: {method}")
        for row in metrics_rows:
            if row["method"] != method:
                continue
            print(
                f"- {row['query']} | P@5={row['precision_at_5']} "
                f"| Judged-pool R@5={row['recall_at_5']} | MRR={row['mrr']} "
                f"| nDCG@10={row['ndcg_at_10']} "
                f"| Unjudged={row['unjudged_retrieved_results']}"
            )
        print(
            f"  Macro average | P@5={precision_macro:.6f} "
            f"| Judged-pool R@5={recall_macro:.6f} "
            f"| MRR={mrr_macro:.6f} | nDCG@10={ndcg_macro:.6f}"
        )

    output_validation_errors = []
    if len(metrics_rows) != 8:
        output_validation_errors.append(
            f"Expected 8 metric rows, found {len(metrics_rows)}"
        )

    from collections import Counter

    metric_query_counts = Counter(row["query"] for row in metrics_rows)
    metric_method_counts = Counter(row["method"] for row in metrics_rows)
    expected_pairs = {
        (query, method)
        for query in EVALUATION_QUERIES
        for method in EVALUATION_METHODS
    }
    actual_pairs = {(row["query"], row["method"]) for row in metrics_rows}
    missing_pairs = expected_pairs - actual_pairs

    if set(metric_query_counts) != set(EVALUATION_QUERIES):
        output_validation_errors.append("Metric rows do not cover exactly 4 evaluation queries")
    if set(metric_method_counts) != set(EVALUATION_METHODS):
        output_validation_errors.append("Metric rows do not cover exactly 2 methods")
    if any(count != 4 for count in metric_method_counts.values()):
        output_validation_errors.append("A method does not have exactly 4 query rows")
    if missing_pairs:
        output_validation_errors.append(
            f"Missing query-method combinations: {sorted(missing_pairs)}"
        )

    print("\nMetric output validation:")
    if output_validation_errors:
        for error in output_validation_errors:
            print(f"- FAILED: {error}")
        raise SystemExit(1)
    print("- Exactly 4 evaluation queries")
    print("- Exactly 2 methods")
    print("- Exactly 8 metric rows")
    print("- Each method has exactly 4 query rows")
    print("- No missing query-method combinations")

    output_path = write_output(metrics_rows)

    print("\nMacro averages include all four queries for each method.")
    print(
        "Judged-pool recall uses the number of judged relevant candidates "
        "(grade > 0) for that query, not the entire corpus."
    )
    print(
        "IDCG@10 is calculated by sorting every judged candidate grade for "
        "the query in descending order, retaining up to 10 grades, and "
        "applying gain = 2^grade - 1 with the same log2(rank + 1) discount."
    )
    print(
        "These are results from only four queries; no statistical "
        "significance or population generalization is claimed."
    )

    print("\nUnjudged retrieved result counts:")
    for method in sorted(unjudged_by_method):
        print(f"- {method}: {unjudged_by_method[method]}")

    comparison_hash_after = file_sha256(COMPARISON_CSV)
    review_hash_after = file_sha256(REVIEW_CSV)
    print("\nInput file integrity:")
    print(
        "- bm25_original_vs_expanded_comparison.csv unchanged:",
        comparison_hash_before == comparison_hash_after,
    )
    print(
        "- bm25_relevance_review.csv unchanged:",
        review_hash_before == review_hash_after,
    )
    print(f"\nExact output path: {output_path}")


if __name__ == "__main__":
    main()
