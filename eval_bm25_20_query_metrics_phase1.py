"""Evaluate Phase 1 BM25 results against the reviewed candidate pool.

Metric definitions:
- P@5: grade-positive retrieved results in ranks 1-5 divided by 5.
- Judged-pool R@5: grade-positive retrieved results divided by all
  grade-positive candidates in that query's reviewed pool.
- MRR@5: reciprocal rank of the first retrieved result with grade > 0.
- nDCG@5: gain (2 ** grade) - 1, discounted by log2(rank + 1);
  ideal DCG uses the five highest grades in the reviewed pool.

Retrieval rows provide Phase 1 ranks. Review rank columns are intentionally
not used because they describe the earlier benchmark run.
"""

import csv
import hashlib
import math
import os
import tempfile
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
METADATA_DIR = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata"

RETRIEVAL_PATH = (
    METADATA_DIR / "bm25_20_query_retrieval_phase1_20261207.csv"
)
RETRIEVAL_SUMMARY_PATH = (
    METADATA_DIR / "bm25_20_query_retrieval_summary_phase1_20261207.csv"
)
REVIEW_PATH = (
    METADATA_DIR / "bm25_20_query_relevance_review_phase1_20261207.csv"
)
BENCHMARK_PATH = (
    METADATA_DIR / "bm25_20_query_benchmark_repaired_20261206.csv"
)
ORIGINAL_REVIEW_PATH = (
    METADATA_DIR / "bm25_20_query_relevance_review_20261206.csv"
)

PER_QUERY_OUTPUT = (
    METADATA_DIR / "bm25_20_query_metrics_phase1_per_query_20261207.csv"
)
METHOD_OUTPUT = (
    METADATA_DIR / "bm25_20_query_metrics_phase1_summary_20261207.csv"
)
CATEGORY_OUTPUT = (
    METADATA_DIR / "bm25_20_query_metrics_phase1_by_category_20261207.csv"
)
AUDIT_OUTPUT = (
    METADATA_DIR / "bm25_20_query_metrics_phase1_audit_20261207.txt"
)

METHODS = ("Original BM25", "Expanded BM25")
CATEGORIES = ("Roman Urdu", "Urdu", "English", "Cross-lingual")
EXPECTED_QUERY_COUNT = 20
EXPECTED_RETRIEVAL_ROWS = 185
EXPECTED_SUMMARY_ROWS = 40
EXPECTED_REVIEW_ROWS = 114
EXPECTED_ORIGINAL_REVIEW_ROWS = 110
APPENDED_R05_CANDIDATES = {
    "ur_wiki_renewable_energy_chunk_2",
    "ur_wiki_renewable_energy_chunk_3",
    "ur_wiki_renewable_energy_chunk_4",
    "ur_wiki_renewable_energy_chunk_5",
}

BENCHMARK_COLUMNS = {
    "query_id",
    "category",
    "query",
    "query_language",
    "expected_target_language",
}
RETRIEVAL_COLUMNS = {
    "query_id",
    "category",
    "query",
    "method",
    "rank",
    "chunk_id",
    "score",
}
SUMMARY_COLUMNS = {
    "query_id",
    "category",
    "method",
    "retrieved_count",
    "no_results",
}
REVIEW_COLUMNS = {
    "query_id",
    "category",
    "query",
    "query_language",
    "expected_target_language",
    "chunk_id",
    "document_name",
    "document_language",
    "language_match",
    "relevance_grade",
    "review_status",
    "reviewer_note",
    "text",
}

PER_QUERY_FIELDS = [
    "query_id",
    "category",
    "query",
    "method",
    "retrieved_count",
    "judged_relevant_count",
    "relevant_in_top5",
    "precision_at_5",
    "judged_pool_recall_at_5",
    "reciprocal_rank",
    "ndcg_at_5",
]
SUMMARY_FIELDS = [
    "method",
    "query_count",
    "macro_precision_at_5",
    "macro_judged_pool_recall_at_5",
    "macro_mrr_at_5",
    "macro_ndcg_at_5",
]
CATEGORY_FIELDS = [
    "category",
    "method",
    "query_count",
    "macro_precision_at_5",
    "macro_judged_pool_recall_at_5",
    "macro_mrr_at_5",
    "macro_ndcg_at_5",
]
METRIC_FIELDS = (
    "precision_at_5",
    "judged_pool_recall_at_5",
    "reciprocal_rank",
    "ndcg_at_5",
)


class ValidationError(ValueError):
    """Raised when Phase 1 inputs cannot safely be evaluated."""


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValidationError("CSV has no header: {}".format(path))
        return list(reader), reader.fieldnames


def require_columns(fieldnames, required, label):
    missing = required - set(fieldnames)
    if missing:
        raise ValidationError(
            "{} is missing columns: {}".format(label, sorted(missing))
        )


def gain(grade):
    return (2 ** grade) - 1


def ndcg_at_5(ranked_grades, candidate_grades):
    dcg = sum(
        gain(grade) / math.log2(rank + 1)
        for rank, grade in enumerate(ranked_grades[:5], start=1)
    )
    ideal_grades = sorted(candidate_grades, reverse=True)[:5]
    idcg = sum(
        gain(grade) / math.log2(rank + 1)
        for rank, grade in enumerate(ideal_grades, start=1)
    )
    return dcg / idcg if idcg else 0.0


def validate_phase1_data(
    benchmark_rows,
    summary_rows,
    retrieval_rows,
    review_rows,
    original_review_rows,
):
    if len(benchmark_rows) != EXPECTED_QUERY_COUNT:
        raise ValidationError(
            "Expected {} benchmark queries, found {}".format(
                EXPECTED_QUERY_COUNT, len(benchmark_rows)
            )
        )
    query_ids = [row["query_id"] for row in benchmark_rows]
    if any(not query_id for query_id in query_ids):
        raise ValidationError("Benchmark contains an empty query_id")
    if len(query_ids) != len(set(query_ids)):
        raise ValidationError("Benchmark contains duplicate query_ids")

    benchmark_by_id = {row["query_id"]: row for row in benchmark_rows}
    category_counts = defaultdict(int)
    for row in benchmark_rows:
        if row["category"] not in CATEGORIES:
            raise ValidationError(
                "Unexpected benchmark category: {}".format(row["category"])
            )
        category_counts[row["category"]] += 1
    if set(category_counts) != set(CATEGORIES):
        raise ValidationError("Benchmark does not contain all four categories")

    original_pairs = [
        (row["query_id"], row["chunk_id"])
        for row in original_review_rows
    ]
    if len(original_review_rows) != EXPECTED_ORIGINAL_REVIEW_ROWS:
        raise ValidationError(
            "Expected {} original review rows, found {}".format(
                EXPECTED_ORIGINAL_REVIEW_ROWS, len(original_review_rows)
            )
        )
    if len(original_pairs) != len(set(original_pairs)):
        raise ValidationError("Original review contains duplicate query/chunk pairs")

    review_pairs = [
        (row["query_id"], row["chunk_id"])
        for row in review_rows
    ]
    if len(review_pairs) != len(set(review_pairs)):
        raise ValidationError("Phase 1 review contains duplicate query/chunk pairs")
    if len(review_rows) != EXPECTED_REVIEW_ROWS:
        raise ValidationError(
            "Expected {} Phase 1 review rows, found {}".format(
                EXPECTED_REVIEW_ROWS, len(review_rows)
            )
        )
    if review_rows[:EXPECTED_ORIGINAL_REVIEW_ROWS] != original_review_rows:
        raise ValidationError(
            "The original 110 judgments are not unchanged and in order"
        )

    appended_rows = review_rows[EXPECTED_ORIGINAL_REVIEW_ROWS:]
    appended_pairs = {
        (row["query_id"], row["chunk_id"])
        for row in appended_rows
    }
    expected_appended_pairs = {
        ("R05", chunk_id) for chunk_id in APPENDED_R05_CANDIDATES
    }
    if (
        len(appended_rows) != 4
        or appended_pairs != expected_appended_pairs
        or any(
            row["relevance_grade"] != "1"
            or row["review_status"] != "REVIEWED"
            for row in appended_rows
        )
    ):
        raise ValidationError(
            "Phase 1 review must append only the four approved R05 grade-1 rows"
        )

    review_by_pair = {}
    for row in review_rows:
        query_id = row["query_id"]
        if query_id not in benchmark_by_id:
            raise ValidationError(
                "Review row has unknown query_id: {}".format(query_id)
            )
        benchmark = benchmark_by_id[query_id]
        for column in (
            "category",
            "query",
            "query_language",
            "expected_target_language",
        ):
            if row[column] != benchmark[column]:
                raise ValidationError(
                    "Conflicting {} for review query {}".format(
                        column, query_id
                    )
                )
        if row["review_status"] != "REVIEWED":
            raise ValidationError(
                "Non-REVIEWED candidate: {}/{}".format(
                    query_id, row["chunk_id"]
                )
            )
        if row["relevance_grade"] not in {"0", "1", "2"}:
            raise ValidationError(
                "Invalid relevance grade for {}/{}".format(
                    query_id, row["chunk_id"]
                )
            )
        review_by_pair[(query_id, row["chunk_id"])] = row

    if len(summary_rows) != EXPECTED_SUMMARY_ROWS:
        raise ValidationError(
            "Expected {} summary rows, found {}".format(
                EXPECTED_SUMMARY_ROWS, len(summary_rows)
            )
        )
    summary_by_pair = {}
    for row in summary_rows:
        key = (row["query_id"], row["method"])
        if key in summary_by_pair:
            raise ValidationError(
                "Duplicate summary query/method pair: {}".format(key)
            )
        if row["query_id"] not in benchmark_by_id:
            raise ValidationError(
                "Summary row has unknown query_id: {}".format(row["query_id"])
            )
        if row["method"] not in METHODS:
            raise ValidationError(
                "Unexpected summary method: {}".format(row["method"])
            )
        benchmark = benchmark_by_id[row["query_id"]]
        if row["category"] != benchmark["category"]:
            raise ValidationError(
                "Conflicting summary category for {}".format(row["query_id"])
            )
        try:
            count = int(row["retrieved_count"])
        except ValueError as error:
            raise ValidationError("Invalid summary retrieved_count") from error
        if count < 0 or count > 5:
            raise ValidationError("Summary retrieved_count must be in 0..5")
        if row["no_results"] not in {"yes", "no"}:
            raise ValidationError("Invalid summary no_results value")
        summary_by_pair[key] = row

    expected_summary_pairs = {
        (query_id, method)
        for query_id in query_ids
        for method in METHODS
    }
    if set(summary_by_pair) != expected_summary_pairs:
        raise ValidationError(
            "Summary does not cover every benchmark query and method"
        )

    if len(retrieval_rows) != EXPECTED_RETRIEVAL_ROWS:
        raise ValidationError(
            "Expected {} retrieval rows, found {}".format(
                EXPECTED_RETRIEVAL_ROWS, len(retrieval_rows)
            )
        )
    seen_ranks = set()
    seen_method_chunks = set()
    retrieval_groups = defaultdict(list)
    for row in retrieval_rows:
        query_id = row["query_id"]
        method = row["method"]
        chunk_id = row["chunk_id"]
        if query_id not in benchmark_by_id:
            raise ValidationError(
                "Retrieval row has unknown query_id: {}".format(query_id)
            )
        if method not in METHODS:
            raise ValidationError(
                "Unexpected retrieval method: {}".format(method)
            )
        benchmark = benchmark_by_id[query_id]
        if row["query"] != benchmark["query"] or row["category"] != benchmark["category"]:
            raise ValidationError(
                "Conflicting retrieval query/category for {}".format(query_id)
            )
        try:
            rank = int(row["rank"])
            score = float(row["score"])
        except ValueError as error:
            raise ValidationError(
                "Invalid retrieval rank or score for {}/{}".format(
                    query_id, chunk_id
                )
            ) from error
        if rank < 1 or rank > 5:
            raise ValidationError("Retrieval ranks must be in 1..5")
        if not math.isfinite(score) or score <= 0:
            raise ValidationError(
                "Retrieval scores must be finite and positive"
            )
        rank_key = (query_id, method, rank)
        method_chunk_key = (query_id, method, chunk_id)
        if rank_key in seen_ranks:
            raise ValidationError(
                "Duplicate retrieval query/method/rank: {}".format(rank_key)
            )
        if method_chunk_key in seen_method_chunks:
            raise ValidationError(
                "Duplicate retrieval query/method/chunk: {}".format(
                    method_chunk_key
                )
            )
        seen_ranks.add(rank_key)
        seen_method_chunks.add(method_chunk_key)
        if (query_id, chunk_id) not in review_by_pair:
            raise ValidationError(
                "Retrieved candidate has no judgment: {}/{}".format(
                    query_id, chunk_id
                )
            )
        retrieval_groups[(query_id, method)].append(row)

    for key in expected_summary_pairs:
        rows = retrieval_groups.get(key, [])
        ranks = sorted(int(row["rank"]) for row in rows)
        expected_ranks = list(range(1, len(rows) + 1))
        summary = summary_by_pair[key]
        if ranks != expected_ranks:
            raise ValidationError(
                "Retrieval ranks are not contiguous for {}".format(key)
            )
        if len(rows) != int(summary["retrieved_count"]):
            raise ValidationError(
                "Retrieval row count disagrees with summary for {}".format(key)
            )
        expected_no_results = "yes" if not rows else "no"
        if summary["no_results"] != expected_no_results:
            raise ValidationError(
                "Summary no_results disagrees with retrieval for {}".format(key)
            )

    for chunk_id in APPENDED_R05_CANDIDATES:
        review_row = review_by_pair.get(("R05", chunk_id))
        if review_row is None or review_row["relevance_grade"] != "1":
            raise ValidationError(
                "Approved R05 judgment is missing: {}".format(chunk_id)
            )
        matches = [
            row for row in retrieval_rows
            if row["query_id"] == "R05"
            and row["method"] == "Expanded BM25"
            and row["chunk_id"] == chunk_id
        ]
        if len(matches) != 1:
            raise ValidationError(
                "Approved R05 candidate must occur once in Expanded results: "
                "{}".format(chunk_id)
            )

    return {
        "benchmark_count": len(benchmark_rows),
        "summary_count": len(summary_rows),
        "retrieval_count": len(retrieval_rows),
        "review_count": len(review_rows),
        "judgment_map": review_by_pair,
        "summary_map": summary_by_pair,
        "retrieval_groups": retrieval_groups,
    }


def calculate_metrics(benchmark_rows, review_rows, retrieval_rows):
    """Calculate per-query metrics using retrieval ranks and reviewed grades."""

    grades_by_pair = {
        (row["query_id"], row["chunk_id"]): int(row["relevance_grade"])
        for row in review_rows
    }
    candidates_by_query = defaultdict(list)
    for row in review_rows:
        candidates_by_query[row["query_id"]].append(
            int(row["relevance_grade"])
        )

    retrieval_groups = defaultdict(list)
    for row in retrieval_rows:
        key = (row["query_id"], row["chunk_id"])
        if key not in grades_by_pair:
            raise ValidationError(
                "Retrieved candidate has no judgment: {}".format(key)
            )
        retrieval_groups[(row["query_id"], row["method"])].append(row)

    per_query = []
    for benchmark in sorted(benchmark_rows, key=lambda row: row["query_id"]):
        query_id = benchmark["query_id"]
        candidate_grades = candidates_by_query[query_id]
        judged_relevant_count = sum(
            grade > 0 for grade in candidate_grades
        )

        for method in METHODS:
            retrieved = sorted(
                retrieval_groups.get((query_id, method), []),
                key=lambda row: int(row["rank"]),
            )
            ranked_grades = [
                grades_by_pair[(query_id, row["chunk_id"])]
                for row in retrieved
            ]
            relevant_in_top5 = sum(grade > 0 for grade in ranked_grades)
            reciprocal_rank = 0.0
            for row, grade in zip(retrieved, ranked_grades):
                if grade > 0:
                    reciprocal_rank = 1.0 / int(row["rank"])
                    break

            per_query.append(
                {
                    "query_id": query_id,
                    "category": benchmark["category"],
                    "query": benchmark["query"],
                    "method": method,
                    "retrieved_count": len(retrieved),
                    "judged_relevant_count": judged_relevant_count,
                    "relevant_in_top5": relevant_in_top5,
                    "precision_at_5": relevant_in_top5 / 5.0,
                    "judged_pool_recall_at_5": (
                        relevant_in_top5 / judged_relevant_count
                        if judged_relevant_count else 0.0
                    ),
                    "reciprocal_rank": reciprocal_rank,
                    "ndcg_at_5": ndcg_at_5(
                        ranked_grades, candidate_grades
                    ),
                }
            )
    return per_query


def calculate_independently(benchmark_rows, review_rows, retrieval_rows):
    """Recalculate all metrics via direct query/method loops."""

    pool = defaultdict(dict)
    for row in review_rows:
        query_id = row["query_id"]
        chunk_id = row["chunk_id"]
        if chunk_id in pool[query_id]:
            raise ValidationError(
                "Duplicate judgment key: {}/{}".format(query_id, chunk_id)
            )
        pool[query_id][chunk_id] = int(row["relevance_grade"])

    per_query = []
    for benchmark in sorted(benchmark_rows, key=lambda row: row["query_id"]):
        query_id = benchmark["query_id"]
        pool_grades = list(pool[query_id].values())
        relevant_pool_count = sum(grade > 0 for grade in pool_grades)

        for method in METHODS:
            rows = [
                row for row in retrieval_rows
                if row["query_id"] == query_id and row["method"] == method
            ]
            rows.sort(key=lambda row: int(row["rank"]))
            dcg = 0.0
            relevant_count = 0
            reciprocal_rank = 0.0
            for row in rows:
                pair = (query_id, row["chunk_id"])
                if row["chunk_id"] not in pool[query_id]:
                    raise ValidationError(
                        "Retrieved candidate has no judgment: {}".format(pair)
                    )
                grade = pool[query_id][row["chunk_id"]]
                rank = int(row["rank"])
                if grade > 0:
                    relevant_count += 1
                    if reciprocal_rank == 0.0:
                        reciprocal_rank = 1.0 / rank
                dcg += ((2 ** grade) - 1) / math.log2(rank + 1)

            ideal_grades = sorted(pool_grades, reverse=True)[:5]
            idcg = 0.0
            for rank, grade in enumerate(ideal_grades, start=1):
                idcg += ((2 ** grade) - 1) / math.log2(rank + 1)

            per_query.append(
                {
                    "query_id": query_id,
                    "category": benchmark["category"],
                    "query": benchmark["query"],
                    "method": method,
                    "retrieved_count": len(rows),
                    "judged_relevant_count": relevant_pool_count,
                    "relevant_in_top5": relevant_count,
                    "precision_at_5": relevant_count / 5.0,
                    "judged_pool_recall_at_5": (
                        relevant_count / relevant_pool_count
                        if relevant_pool_count else 0.0
                    ),
                    "reciprocal_rank": reciprocal_rank,
                    "ndcg_at_5": dcg / idcg if idcg else 0.0,
                }
            )
    return per_query


def verify_metric_passes(primary, independent, tolerance=1e-10):
    primary_by_key = {
        (row["query_id"], row["method"]): row for row in primary
    }
    independent_by_key = {
        (row["query_id"], row["method"]): row for row in independent
    }
    if set(primary_by_key) != set(independent_by_key):
        raise ValidationError("Independent metric passes have different keys")
    for key, row in primary_by_key.items():
        other = independent_by_key[key]
        for field in (
            "retrieved_count",
            "judged_relevant_count",
            "relevant_in_top5",
        ):
            if row[field] != other[field]:
                raise ValidationError(
                    "Independent integer metric mismatch for {}/{}".format(
                        key, field
                    )
                )
        for field in METRIC_FIELDS:
            if abs(row[field] - other[field]) > tolerance:
                raise ValidationError(
                    "Independent metric mismatch for {}/{}".format(
                        key, field
                    )
                )


def aggregate_metrics(per_query):
    summary_rows = []
    for method in METHODS:
        rows = [row for row in per_query if row["method"] == method]
        if not rows:
            raise ValidationError("No per-query rows for {}".format(method))
        summary = {
            "method": method,
            "query_count": len(rows),
        }
        for field in METRIC_FIELDS:
            output_field = {
                "precision_at_5": "macro_precision_at_5",
                "judged_pool_recall_at_5": "macro_judged_pool_recall_at_5",
                "reciprocal_rank": "macro_mrr_at_5",
                "ndcg_at_5": "macro_ndcg_at_5",
            }[field]
            summary[output_field] = math.fsum(
                row[field] for row in rows
            ) / len(rows)
        summary_rows.append(summary)

    category_rows = []
    for category in CATEGORIES:
        for method in METHODS:
            rows = [
                row for row in per_query
                if row["category"] == category and row["method"] == method
            ]
            if not rows:
                raise ValidationError(
                    "No per-query rows for {}/{}".format(category, method)
                )
            summary = {
                "category": category,
                "method": method,
                "query_count": len(rows),
            }
            for field in METRIC_FIELDS:
                output_field = {
                    "precision_at_5": "macro_precision_at_5",
                    "judged_pool_recall_at_5": "macro_judged_pool_recall_at_5",
                    "reciprocal_rank": "macro_mrr_at_5",
                    "ndcg_at_5": "macro_ndcg_at_5",
                }[field]
                summary[output_field] = math.fsum(
                    row[field] for row in rows
                ) / len(rows)
            category_rows.append(summary)
    return summary_rows, category_rows


def verify_aggregate_averages(per_query, summary_rows, category_rows):
    def verify_group(output_row, rows):
        if output_row["query_count"] != len(rows):
            return False
        output_fields = {
            "precision_at_5": "macro_precision_at_5",
            "judged_pool_recall_at_5": "macro_judged_pool_recall_at_5",
            "reciprocal_rank": "macro_mrr_at_5",
            "ndcg_at_5": "macro_ndcg_at_5",
        }
        for metric, output_field in output_fields.items():
            expected = sum(row[metric] for row in rows) / len(rows)
            if abs(output_row[output_field] - expected) > 1e-12:
                return False
        return True

    for summary in summary_rows:
        rows = [
            row for row in per_query
            if row["method"] == summary["method"]
        ]
        if not verify_group(summary, rows):
            raise ValidationError(
                "Overall average does not match per-query rows"
            )
    for summary in category_rows:
        rows = [
            row for row in per_query
            if row["category"] == summary["category"]
            and row["method"] == summary["method"]
        ]
        if not verify_group(summary, rows):
            raise ValidationError(
                "Category average does not match per-query rows"
            )


def ensure_zero_result_metrics(per_query, summary_rows):
    empty_pairs = {
        (row["query_id"], row["method"])
        for row in summary_rows
        if row["no_results"] == "yes"
    }
    for row in per_query:
        if (row["query_id"], row["method"]) in empty_pairs:
            if row["retrieved_count"] != 0:
                raise ValidationError("Zero-result pair has retrieved rows")
            if any(row[field] != 0.0 for field in METRIC_FIELDS):
                raise ValidationError(
                    "Zero-result pair must have zero-valued metrics"
                )


def _stage_csv(path, fieldnames, rows):
    fd, temporary_name = tempfile.mkstemp(
        prefix="." + path.name + ".",
        suffix=".tmp",
        dir=str(path.parent),
    )
    with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
        file.flush()
        os.fsync(file.fileno())
    return Path(temporary_name)


def _stage_text(path, text):
    fd, temporary_name = tempfile.mkstemp(
        prefix="." + path.name + ".",
        suffix=".tmp",
        dir=str(path.parent),
    )
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as file:
        file.write(text)
        file.flush()
        os.fsync(file.fileno())
    return Path(temporary_name)


def _verify_staged_csv(path, expected_fields, expected_count):
    rows, fields = load_csv(path)
    if fields != expected_fields or len(rows) != expected_count:
        raise ValidationError(
            "Staged output failed schema/count validation: {}".format(path)
        )


def main():
    input_paths = {
        "phase1_retrieval": RETRIEVAL_PATH,
        "phase1_summary": RETRIEVAL_SUMMARY_PATH,
        "phase1_review": REVIEW_PATH,
        "benchmark": BENCHMARK_PATH,
        "original_review": ORIGINAL_REVIEW_PATH,
    }
    output_paths = (
        PER_QUERY_OUTPUT,
        METHOD_OUTPUT,
        CATEGORY_OUTPUT,
        AUDIT_OUTPUT,
    )
    for path in input_paths.values():
        if not path.is_file():
            raise ValidationError("Missing required input: {}".format(path))
    for path in output_paths:
        if path.exists():
            raise ValidationError(
                "Refusing to overwrite existing output: {}".format(path)
            )

    input_hashes_before = {
        label: sha256_file(path) for label, path in input_paths.items()
    }
    benchmark_rows, benchmark_fields = load_csv(BENCHMARK_PATH)
    retrieval_rows, retrieval_fields = load_csv(RETRIEVAL_PATH)
    summary_rows, summary_fields = load_csv(RETRIEVAL_SUMMARY_PATH)
    review_rows, review_fields = load_csv(REVIEW_PATH)
    original_review_rows, original_review_fields = load_csv(
        ORIGINAL_REVIEW_PATH
    )

    require_columns(benchmark_fields, BENCHMARK_COLUMNS, "Benchmark")
    require_columns(retrieval_fields, RETRIEVAL_COLUMNS, "Phase 1 retrieval")
    require_columns(summary_fields, SUMMARY_COLUMNS, "Phase 1 summary")
    require_columns(review_fields, REVIEW_COLUMNS, "Phase 1 review")
    require_columns(original_review_fields, REVIEW_COLUMNS, "Original review")
    if review_fields != original_review_fields:
        raise ValidationError(
            "Original and Phase 1 review schemas are not identical"
        )

    validation = validate_phase1_data(
        benchmark_rows,
        summary_rows,
        retrieval_rows,
        review_rows,
        original_review_rows,
    )
    per_query = calculate_metrics(
        benchmark_rows, review_rows, retrieval_rows
    )
    independent = calculate_independently(
        benchmark_rows, review_rows, retrieval_rows
    )
    verify_metric_passes(per_query, independent)
    if len(per_query) != 40:
        raise ValidationError(
            "Expected 40 per-query rows, found {}".format(len(per_query))
        )
    ensure_zero_result_metrics(per_query, summary_rows)

    summary_metrics, category_metrics = aggregate_metrics(per_query)
    verify_aggregate_averages(
        per_query, summary_metrics, category_metrics
    )
    if len(summary_metrics) != 2 or len(category_metrics) != 8:
        raise ValidationError("Unexpected aggregate output row counts")

    staged = {}
    try:
        staged[PER_QUERY_OUTPUT] = _stage_csv(
            PER_QUERY_OUTPUT, PER_QUERY_FIELDS, per_query
        )
        staged[METHOD_OUTPUT] = _stage_csv(
            METHOD_OUTPUT, SUMMARY_FIELDS, summary_metrics
        )
        staged[CATEGORY_OUTPUT] = _stage_csv(
            CATEGORY_OUTPUT, CATEGORY_FIELDS, category_metrics
        )
        _verify_staged_csv(staged[PER_QUERY_OUTPUT], PER_QUERY_FIELDS, 40)
        _verify_staged_csv(staged[METHOD_OUTPUT], SUMMARY_FIELDS, 2)
        _verify_staged_csv(staged[CATEGORY_OUTPUT], CATEGORY_FIELDS, 8)

        input_hashes_before_publish = {
            label: sha256_file(path)
            for label, path in input_paths.items()
        }
        if input_hashes_before_publish != input_hashes_before:
            raise ValidationError("An input changed during evaluation")

        staged_output_hashes = {
            path.name: sha256_file(staged[path])
            for path in (
                PER_QUERY_OUTPUT,
                METHOD_OUTPUT,
                CATEGORY_OUTPUT,
            )
        }
        zero_result_pairs = [
            "{}/{}".format(row["query_id"], row["method"])
            for row in summary_rows
            if row["no_results"] == "yes"
        ]
        report_lines = [
            "Phase 1 BM25 metrics evaluation audit",
            "",
            "Validation: PASS",
            "- 20 unique benchmark queries.",
            "- 40 unique query-method summary pairs.",
            "- Retrieval ranks contiguous and consistent with summary counts.",
            "- Review contains 114 unique reviewed query/chunk pairs.",
            "- All 185 retrieval rows join to one reviewed grade.",
            "- Four approved R05 grade-1 candidates included.",
            "- Original 110 review rows unchanged and in order.",
            "- Independent per-query recalculation agrees within 1e-10.",
            "- Aggregate and category averages verified from per-query rows.",
            "- Zero-result pairs have zero-valued metrics.",
            "",
            "Row counts:",
            "- Benchmark queries: {}".format(validation["benchmark_count"]),
            "- Retrieval rows: {}".format(validation["retrieval_count"]),
            "- Retrieval summary rows: {}".format(validation["summary_count"]),
            "- Reviewed candidates: {}".format(validation["review_count"]),
            "- Per-query metric rows: {}".format(len(per_query)),
            "- Overall method rows: {}".format(len(summary_metrics)),
            "- Category-method rows: {}".format(len(category_metrics)),
            "- Zero-result query/method pairs: {}".format(
                ", ".join(zero_result_pairs) if zero_result_pairs else "None"
            ),
            "",
            "Input SHA-256:",
        ]
        report_lines.extend(
            "- {}: {}".format(label, digest)
            for label, digest in input_hashes_before.items()
        )
        report_lines.extend(["", "Metrics output SHA-256:"])
        report_lines.extend(
            "- {}: {}".format(name, digest)
            for name, digest in staged_output_hashes.items()
        )
        report_lines.extend(["", ""])
        staged[AUDIT_OUTPUT] = _stage_text(
            AUDIT_OUTPUT, "\n".join(report_lines)
        )

        if any(path.exists() for path in output_paths):
            raise ValidationError(
                "An output destination appeared during evaluation"
            )
        for destination in output_paths:
            os.rename(str(staged[destination]), str(destination))
            del staged[destination]

        input_hashes_after = {
            label: sha256_file(path) for label, path in input_paths.items()
        }
        if input_hashes_after != input_hashes_before:
            raise ValidationError(
                "An input changed during output publication"
            )
    finally:
        for temporary_path in staged.values():
            try:
                temporary_path.unlink()
            except FileNotFoundError:
                pass

    print("Phase 1 BM25 metrics evaluation: PASS")
    print("Per-query rows: {}".format(len(per_query)))
    print("Overall method rows: {}".format(len(summary_metrics)))
    print("Category-method rows: {}".format(len(category_metrics)))
    for path in output_paths:
        print("Output: {}".format(path))


if __name__ == "__main__":
    main()
