import csv
import hashlib
import math
import os
from collections import Counter, defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
METADATA_DIR = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata"

REVIEW_PATH = METADATA_DIR / "bm25_20_query_relevance_review_20261206.csv"
RETRIEVAL_PATH = METADATA_DIR / "bm25_20_query_retrieval_results_20261206.csv"
SUMMARY_PATH = METADATA_DIR / "bm25_20_query_retrieval_summary_20261206.csv"

PER_QUERY_OUTPUT = METADATA_DIR / "bm25_20_query_metrics_per_query_20261206.csv"
METHOD_OUTPUT = METADATA_DIR / "bm25_20_query_metrics_summary_20261206.csv"
CATEGORY_OUTPUT = METADATA_DIR / "bm25_20_query_metrics_by_category_20261206.csv"

METHODS = ("Original BM25", "Expanded BM25")
CATEGORIES = ("Roman Urdu", "Urdu", "English", "Cross-lingual")


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return list(reader), reader.fieldnames or []


def required_columns(fieldnames, required, label):
    missing = set(required) - set(fieldnames)
    if missing:
        raise RuntimeError(
            f"{label} schema mismatch: missing columns {sorted(missing)}"
        )


def gain(grade):
    return (2 ** grade) - 1


def ndcg_at_5(ranked_grades, candidate_grades):
    dcg = 0.0
    for rank, grade in enumerate(ranked_grades[:5], start=1):
        dcg += gain(grade) / math.log2(rank + 1)

    ideal_grades = sorted(candidate_grades, reverse=True)[:5]
    idcg = sum(
        gain(grade) / math.log2(rank + 1)
        for rank, grade in enumerate(ideal_grades, start=1)
    )
    return dcg / idcg if idcg != 0 else 0.0


def calculate_metrics(review_rows, retrieval_rows):
    """Primary calculation pass."""
    candidates_by_query = defaultdict(list)
    query_info = {}

    for row in review_rows:
        query_id = row["query_id"]
        candidates_by_query[query_id].append(row)
        if query_id not in query_info:
            query_info[query_id] = {
                "category": row["category"],
                "query": row["query"],
            }

    retrieval_by_method = defaultdict(list)
    for row in retrieval_rows:
        retrieval_by_method[(row["query_id"], row["method"])].append(row)

    per_query = []
    for query_id in sorted(query_info):
        category = query_info[query_id]["category"]
        query = query_info[query_id]["query"]
        candidate_rows = candidates_by_query[query_id]
        judged_relevant_count = sum(
            int(row["relevance_grade"]) > 0 for row in candidate_rows
        )
        candidate_grades = [int(row["relevance_grade"]) for row in candidate_rows]

        for method in METHODS:
            rank_column = (
                "original_rank" if method == "Original BM25"
                else "expanded_rank"
            )

            retrieved = []
            for row in candidate_rows:
                rank_text = row[rank_column].strip()
                if rank_text:
                    rank = int(rank_text)
                    if 1 <= rank <= 5:
                        retrieved.append((rank, row))

            retrieved.sort(key=lambda item: item[0])
            assert len(retrieved) == len(
                {rank for rank, _ in retrieved}
            )

            ranked_grades = []
            relevant_in_top5 = 0
            reciprocal_rank = 0.0

            for rank, row in retrieved:
                grade = int(row["relevance_grade"])
                ranked_grades.append(grade)
                if grade > 0:
                    relevant_in_top5 += 1
                    if reciprocal_rank == 0.0:
                        reciprocal_rank = 1.0 / rank

            precision = relevant_in_top5 / 5.0
            # Judged-pool recall is based on the reviewed candidate pool,
            # not exhaustive corpus recall.
            recall = (
                relevant_in_top5 / judged_relevant_count
                if judged_relevant_count > 0
                else 0.0
            )
            ndcg = ndcg_at_5(ranked_grades, candidate_grades)

            per_query.append(
                {
                    "query_id": query_id,
                    "category": category,
                    "query": query,
                    "method": method,
                    "retrieved_count": len(retrieved),
                    "judged_relevant_count": judged_relevant_count,
                    "relevant_in_top5": relevant_in_top5,
                    "precision_at_5": precision,
                    "judged_pool_recall_at_5": recall,
                    "reciprocal_rank": reciprocal_rank,
                    "ndcg_at_5": ndcg,
                }
            )

    return per_query


def calculate_independently(review_rows, retrieval_rows):
    """Second validation pass using direct, independent loops."""
    pool = {}
    query_categories = {}
    for row in review_rows:
        pool[(row["query_id"], row["chunk_id"])] = int(row["relevance_grade"])
        query_categories[row["query_id"]] = row["category"]

    query_ids = sorted(set(row["query_id"] for row in review_rows))
    all_grades = {}
    for query_id in query_ids:
        all_grades[query_id] = [
            grade
            for (candidate_query_id, _), grade in pool.items()
            if candidate_query_id == query_id
        ]

    retrieved_keys = defaultdict(set)
    ranks = {}
    scores = {}
    for row in retrieval_rows:
        method = row["method"]
        query_id = row["query_id"]
        chunk_id = row["chunk_id"]
        rank = int(row["rank"])
        key = (query_id, method)
        pair = (query_id, chunk_id)
        retrieved_keys[key].add(pair)
        ranks[(query_id, method, chunk_id)] = rank
        scores[(query_id, method, chunk_id)] = float(row["score"])

    independent = []
    for query_id in query_ids:
        for method in METHODS:
            rank_field = "original_rank" if method == "Original BM25" else "expanded_rank"
            review_pairs = [
                row for row in review_rows
                if row["query_id"] == query_id
            ]
            method_pairs = []
            for row in review_pairs:
                rank_text = row[rank_field].strip()
                if rank_text:
                    rank = int(rank_text)
                    if rank <= 5:
                        method_pairs.append((rank, row["chunk_id"], int(row["relevance_grade"])))

            method_pairs.sort(key=lambda value: value[0])
            grades = [grade for _, _, grade in method_pairs]
            relevant_count = sum(1 for grade in grades if grade > 0)
            judged_relevant = sum(1 for grade in all_grades[query_id] if grade > 0)

            rr = 0.0
            for rank, _, grade in method_pairs:
                if grade > 0:
                    rr = 1.0 / rank
                    break

            dcg = sum(
                ((2 ** grade) - 1) / math.log2(rank + 1)
                for rank, _, grade in method_pairs
            )
            ideal = sorted(all_grades[query_id], reverse=True)[:5]
            idcg = sum(
                ((2 ** grade) - 1) / math.log2(rank + 1)
                for rank, grade in enumerate(ideal, start=1)
            )

            independent.append(
                {
                    "query_id": query_id,
                    "category": query_categories[query_id],
                    "query": next(
                        row["query"] for row in review_rows
                        if row["query_id"] == query_id
                    ),
                    "method": method,
                    "retrieved_count": len(method_pairs),
                    "judged_relevant_count": judged_relevant,
                    "relevant_in_top5": relevant_count,
                    "precision_at_5": relevant_count / 5.0,
                    "judged_pool_recall_at_5": (
                        relevant_count / judged_relevant
                        if judged_relevant else 0.0
                    ),
                    "reciprocal_rank": rr,
                    "ndcg_at_5": dcg / idcg if idcg else 0.0,
                }
            )
    return independent


def atomic_write_csv(path, fieldnames, rows):
    temp_path = path.with_name(path.name + ".tmp")
    with temp_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        file.flush()
        os.fsync(file.fileno())
    os.replace(temp_path, path)


def main():
    input_paths = (REVIEW_PATH, RETRIEVAL_PATH, SUMMARY_PATH)
    for path in input_paths:
        if not path.is_file():
            raise RuntimeError(f"Missing required input: {path}")

    input_hashes_before = {path: sha256(path) for path in input_paths}

    output_paths = (PER_QUERY_OUTPUT, METHOD_OUTPUT, CATEGORY_OUTPUT)
    for path in output_paths:
        if path.exists():
            raise RuntimeError(f"Refusing to overwrite existing output: {path}")

    review_rows, review_fields = load_csv(REVIEW_PATH)
    retrieval_rows, retrieval_fields = load_csv(RETRIEVAL_PATH)
    retrieval_summary_rows, summary_fields = load_csv(SUMMARY_PATH)

    required_columns(
        review_fields,
        {
            "query_id", "category", "query", "chunk_id", "relevance_grade",
            "review_status", "original_rank", "expanded_rank",
        },
        "Relevance review",
    )
    required_columns(
        retrieval_fields,
        {"query_id", "category", "query", "method", "rank", "chunk_id", "score"},
        "Retrieval results",
    )
    required_columns(
        summary_fields,
        {"query_id", "category", "method", "retrieved_count", "no_results"},
        "Retrieval summary",
    )

    print("Schema checks:")
    print(f"- Relevance review: PASS ({len(review_fields)} columns)")
    print(f"- Retrieval results: PASS ({len(retrieval_fields)} columns)")
    print(f"- Retrieval summary: PASS ({len(summary_fields)} columns)")

    if len(review_rows) != 110:
        raise RuntimeError(
            f"Expected 110 reviewed candidates, found {len(review_rows)}"
        )

    query_ids = {row["query_id"] for row in review_rows}
    if len(query_ids) != 20:
        raise RuntimeError(
            f"Expected 20 unique queries, found {len(query_ids)}"
        )

    pairs = [(row["query_id"], row["chunk_id"]) for row in review_rows]
    if len(pairs) != len(set(pairs)):
        raise RuntimeError("Duplicate query_id/chunk_id candidates found")

    invalid_grades = [
        row["relevance_grade"]
        for row in review_rows
        if row["relevance_grade"].strip() not in {"0", "1", "2"}
    ]
    if invalid_grades:
        raise RuntimeError(
            f"Invalid relevance grades found: {sorted(set(invalid_grades))}"
        )

    nonreviewed = [
        row["query_id"] for row in review_rows
        if row["review_status"].strip() != "REVIEWED"
    ]
    if nonreviewed:
        raise RuntimeError(
            f"Found non-REVIEWED candidates: {sorted(set(nonreviewed))}"
        )

    candidate_counts = Counter(row["query_id"] for row in review_rows)
    invalid_counts = {
        query_id: count
        for query_id, count in candidate_counts.items()
        if (query_id in {"R01", "R02"} and count != 10)
        or (query_id not in {"R01", "R02"} and count != 5)
    }
    if invalid_counts:
        raise RuntimeError(
            f"Unexpected candidate counts: {invalid_counts}"
        )

    print("Review integrity checks:")
    print("- 110 reviewed candidates: PASS")
    print("- 20 unique queries: PASS")
    print("- Grade values 0/1/2: PASS")
    print("- All review_status values REVIEWED: PASS")
    print("- R01/R02 = 10; every other query = 5: PASS")
    print("- Unique query_id/chunk_id pairs: PASS")

    review_by_pair = {
        (row["query_id"], row["chunk_id"]): row
        for row in review_rows
    }

    ranks_seen = defaultdict(set)
    pairs_seen = set()
    for row in retrieval_rows:
        query_id = row["query_id"]
        chunk_id = row["chunk_id"]
        method = row["method"]
        key = (query_id, chunk_id)

        if key not in review_by_pair:
            raise RuntimeError(
                f"Retrieved candidate lacks review judgment: {key}"
            )
        if (query_id, method, chunk_id) in pairs_seen:
            raise RuntimeError(
                f"Duplicate retrieved method pair: {(query_id, method, chunk_id)}"
            )
        pairs_seen.add((query_id, method, chunk_id))

        rank = int(row["rank"])
        if rank < 1 or rank > 5:
            raise RuntimeError(
                f"Invalid retrieved rank {rank} for {query_id}/{method}"
            )
        rank_key = (query_id, method)
        if rank in ranks_seen[rank_key]:
            raise RuntimeError(
                f"Duplicate rank {rank} for {rank_key}"
            )
        ranks_seen[rank_key].add(rank)

        review_row = review_by_pair[key]
        rank_field = (
            "original_rank" if method == "Original BM25"
            else "expanded_rank"
        )
        if method not in METHODS:
            raise RuntimeError(f"Unexpected retrieval method: {method}")
        if review_row[rank_field].strip() != str(rank):
            raise RuntimeError(
                f"Rank mismatch for {key} in {method}: "
                f"results={rank}, review={review_row[rank_field]}"
            )

    print("Retrieval join/rank checks:")
    print("- Every retrieved candidate has a judgment: PASS")
    print("- No duplicate query-chunk retrieval pairs: PASS")
    print("- Ranks 1-5 and unique per query/method: PASS")
    print("- Retrieval ranks match pooled review ranks: PASS")

    summary_pairs = {
        (row["query_id"], row["method"])
        for row in retrieval_summary_rows
    }
    expected_summary_pairs = {
        (query_id, method)
        for query_id in query_ids
        for method in METHODS
    }
    if summary_pairs != expected_summary_pairs:
        raise RuntimeError(
            "Retrieval summary does not contain exactly one row "
            "for every query and method"
        )
    if len(retrieval_summary_rows) != 40:
        raise RuntimeError(
            f"Expected 40 retrieval summary rows, found "
            f"{len(retrieval_summary_rows)}"
        )

    per_query = calculate_metrics(review_rows, retrieval_rows)
    if len(per_query) != 40:
        raise RuntimeError(
            f"Expected 40 per-query metric rows, found {len(per_query)}"
        )

    independent = calculate_independently(review_rows, retrieval_rows)
    independent_map = {
        (row["query_id"], row["method"]): row
        for row in independent
    }
    for row in per_query:
        independent_row = independent_map[(row["query_id"], row["method"])]
        for field in (
            "retrieved_count",
            "judged_relevant_count",
            "relevant_in_top5",
        ):
            if row[field] != independent_row[field]:
                raise RuntimeError(
                    f"Independent integer metric mismatch for "
                    f"{row['query_id']}/{row['method']}/{field}"
                )
        for field in (
            "precision_at_5",
            "judged_pool_recall_at_5",
            "reciprocal_rank",
            "ndcg_at_5",
        ):
            if abs(row[field] - independent_row[field]) > 1e-10:
                raise RuntimeError(
                    f"Independent metric mismatch for "
                    f"{row['query_id']}/{row['method']}/{field}: "
                    f"{row[field]} != {independent_row[field]}"
                )
    print("Independent recalculation pass:")
    print("- Agreement with primary pass within 1e-10: PASS")
    print("- Exactly 40 per-query metric rows: PASS")

    per_query.sort(
        key=lambda row: (
            row["query_id"],
            METHODS.index(row["method"]),
        )
    )

    summary_rows = []
    for method in METHODS:
        method_rows = [
            row for row in per_query if row["method"] == method
        ]
        query_count = len(method_rows)
        summary_rows.append(
            {
                "method": method,
                "query_count": query_count,
                "macro_precision_at_5": sum(
                    row["precision_at_5"] for row in method_rows
                ) / query_count,
                "macro_judged_pool_recall_at_5": sum(
                    row["judged_pool_recall_at_5"] for row in method_rows
                ) / query_count,
                "macro_mrr_at_5": sum(
                    row["reciprocal_rank"] for row in method_rows
                ) / query_count,
                "macro_ndcg_at_5": sum(
                    row["ndcg_at_5"] for row in method_rows
                ) / query_count,
            }
        )
    if len(summary_rows) != 2:
        raise RuntimeError("Summary must contain exactly 2 method rows")

    category_rows = []
    for category in CATEGORIES:
        for method in METHODS:
            rows = [
                row for row in per_query
                if row["category"] == category and row["method"] == method
            ]
            if not rows:
                raise RuntimeError(
                    f"No per-query rows for category/method: "
                    f"{category}/{method}"
                )
            category_rows.append(
                {
                    "category": category,
                    "method": method,
                    "query_count": len(rows),
                    "macro_precision_at_5": sum(
                        row["precision_at_5"] for row in rows
                    ) / len(rows),
                    "macro_judged_pool_recall_at_5": sum(
                        row["judged_pool_recall_at_5"] for row in rows
                    ) / len(rows),
                    "macro_mrr_at_5": sum(
                        row["reciprocal_rank"] for row in rows
                    ) / len(rows),
                    "macro_ndcg_at_5": sum(
                        row["ndcg_at_5"] for row in rows
                    ) / len(rows),
                }
            )
    if len(category_rows) != 8:
        raise RuntimeError(
            f"Expected 8 category rows, found {len(category_rows)}"
        )

    per_query_fields = [
        "query_id", "category", "query", "method", "retrieved_count",
        "judged_relevant_count", "relevant_in_top5", "precision_at_5",
        "judged_pool_recall_at_5", "reciprocal_rank", "ndcg_at_5",
    ]
    summary_fields = [
        "method", "query_count", "macro_precision_at_5",
        "macro_judged_pool_recall_at_5", "macro_mrr_at_5",
        "macro_ndcg_at_5",
    ]
    category_fields = [
        "category", "method", "query_count", "macro_precision_at_5",
        "macro_judged_pool_recall_at_5", "macro_mrr_at_5",
        "macro_ndcg_at_5",
    ]

    atomic_write_csv(PER_QUERY_OUTPUT, per_query_fields, per_query)
    atomic_write_csv(METHOD_OUTPUT, summary_fields, summary_rows)
    atomic_write_csv(CATEGORY_OUTPUT, category_fields, category_rows)

    hashes_after = {path: sha256(path) for path in input_paths}
    if hashes_after != input_hashes_before:
        raise RuntimeError(
            "An input file changed byte-for-byte during execution"
        )
    print("Output structure checks:")
    print("- 40 per-query rows: PASS")
    print("- 2 method summary rows: PASS")
    print("- 8 category summary rows: PASS")
    print("Input SHA-256 unchanged:")
    for path in input_paths:
        print(f"- PASS {path.name}")

    print("Summary metrics:")
    for row in summary_rows:
        print(
            f"- {row['method']}: "
            f"P@5={row['macro_precision_at_5']:.12f}, "
            f"Judged-pool R@5={row['macro_judged_pool_recall_at_5']:.12f}, "
            f"MRR@5={row['macro_mrr_at_5']:.12f}, "
            f"nDCG@5={row['macro_ndcg_at_5']:.12f}"
        )

    print("Category metrics:")
    for row in category_rows:
        print(
            f"- {row['category']} / {row['method']}: "
            f"P@5={row['macro_precision_at_5']:.12f}, "
            f"Judged-pool R@5={row['macro_judged_pool_recall_at_5']:.12f}, "
            f"MRR@5={row['macro_mrr_at_5']:.12f}, "
            f"nDCG@5={row['macro_ndcg_at_5']:.12f}"
        )

    print("Output paths:")
    for path in output_paths:
        print(f"- {path}")

    print(
        "No statistical significance or corpus-generalization claim is made "
        "from these 20 queries."
    )


if __name__ == "__main__":
    main()
