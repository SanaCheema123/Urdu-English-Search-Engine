
import csv
import math
from pathlib import Path
from collections import defaultdict
from statistics import mean

from backend.app.retrieval.bm25_search import BM25Search
from backend.app.retrieval.corpus_loader import load_corpus_chunks


# ============================================================
# PATHS
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

META = (
    ROOT
    / "backend"
    / "data"
    / "corpus"
    / "metadata"
)

QUERIES_FILE = (
    META / "bm25_20_query_benchmark_repaired_20261206.csv"
)

JUDGMENTS_FILE = (
    META / "bm25_20_query_relevance_review_phase2_20261208.csv"
)

BASELINE_FILE = (
    META / "rrf_bm25_20_query_summary_phase2_20261208.csv"
)

OUTPUT_RESULTS = META / "ablation_results_20261208.csv"
OUTPUT_METRICS = META / "ablation_metrics_20261208.csv"
OUTPUT_SUMMARY = META / "ablation_summary_20261208.csv"
OUTPUT_COMPARISON = META / "ablation_comparison_20261208.csv"


# ============================================================
# CONFIGURATION
# ============================================================

K = 60
TOP_K = 5

METHODS = [
    "A_Current_RRF",
    "B_Urdu_Only",
    "C_Original_Urdu_RRF",
    "D_Weighted_RRF",
]


# ============================================================
# CSV HELPERS
# ============================================================

def read_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"No rows to write: {path}")

    # FIX:
    # Build a union of all columns across every row.
    # This supports baseline and ablation rows
    # having different fields.
    fieldnames = list(
        dict.fromkeys(
            key
            for row in rows
            for key in row.keys()
        )
    )

    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(rows)


# ============================================================
# RAW BM25 RANKING
# ============================================================

def raw_variant_ranking(engine, variant):

    tokens = engine.tokenize(variant)

    if not tokens:
        return []

    scores = engine.bm25.get_scores(tokens)

    token_set = set(tokens)

    matching_indices = [
        index
        for index, document_tokens
        in enumerate(engine.tokenized_documents)

        if token_set.intersection(document_tokens)
    ]

    matching_indices.sort(
        key=lambda index: (
            -float(scores[index]),
            engine.documents[index]["chunk_id"],
        )
    )

    results = []

    for index in matching_indices:

        document = engine.documents[index].copy()

        document["raw_score"] = float(scores[index])

        results.append(document)

    return results


# ============================================================
# RECIPROCAL RANK FUSION
# ============================================================

def fuse_rankings(rankings, weights=None):

    if weights is None:
        weights = [1.0] * len(rankings)

    if len(rankings) != len(weights):
        raise ValueError(
            "Number of rankings and weights must match."
        )

    fused_scores = {}
    documents = {}

    for ranking, weight in zip(rankings, weights):

        for rank, document in enumerate(
            ranking,
            start=1
        ):

            chunk_id = document["chunk_id"]

            contribution = weight / (K + rank)

            fused_scores[chunk_id] = (
                fused_scores.get(chunk_id, 0.0)
                + contribution
            )

            documents[chunk_id] = document

    fused_results = []

    for chunk_id, score in fused_scores.items():

        result = documents[chunk_id].copy()

        result["score"] = score

        fused_results.append(result)

    fused_results.sort(
        key=lambda item: (
            -item["score"],
            item["chunk_id"],
        )
    )

    return fused_results[:TOP_K]


# ============================================================
# FOUR ABLATION METHODS
# ============================================================

def get_method_results(engine, query):

    variants = engine.get_query_variants(query)

    if not variants:
        return {
            method: []
            for method in METHODS
        }

    # For queries that do not generate Roman Urdu variants,
    # all methods use the original query.
    if len(variants) == 1:

        ranking = raw_variant_ranking(
            engine,
            variants[0]
        )

        return {
            method: ranking[:TOP_K]
            for method in METHODS
        }

    # Expected variant order:
    # 0 = Original query
    # 1 = English-normalized query
    # 2 = Urdu-script query
    # 3+ = Additional translated variants, if generated

    if len(variants) < 3:
        raise ValueError(
            f"Urdu variant missing for query: {query}"
        )

    raw_rankings = [
        raw_variant_ranking(engine, variant)
        for variant in variants
    ]

    original_ranking = raw_rankings[0]
    urdu_ranking = raw_rankings[2]

    # A: Current RRF - all generated variants
    method_a = fuse_rankings(raw_rankings)

    # B: Urdu-only BM25
    method_b = urdu_ranking[:TOP_K]

    # C: Original + Urdu-script RRF
    method_c = fuse_rankings(
        [
            original_ranking,
            urdu_ranking,
        ]
    )

    # D: Weighted RRF
    # Original query = 0.25
    # Urdu-script query = 0.75
    method_d = fuse_rankings(
        [
            original_ranking,
            urdu_ranking,
        ],
        weights=[
            0.25,
            0.75,
        ],
    )

    return {
        "A_Current_RRF": method_a,
        "B_Urdu_Only": method_b,
        "C_Original_Urdu_RRF": method_c,
        "D_Weighted_RRF": method_d,
    }


# ============================================================
# EVALUATION METRICS
# ============================================================

def calculate_metrics(
    results,
    judgments,
    expected_language
):

    judged = 0
    relevant = 0
    language_matches = 0
    first_relevant_rank = 0

    actual_gains = []

    for rank in range(TOP_K):

        if rank < len(results):

            result = results[rank]

            chunk_id = result["chunk_id"]

        else:

            result = None
            chunk_id = None

        grade = judgments.get(chunk_id)

        if grade is not None:

            judged += 1

            if grade >= 1:

                relevant += 1

                if first_relevant_rank == 0:
                    first_relevant_rank = rank + 1

            gain = (2 ** grade) - 1

            actual_gains.append(gain)

        else:

            # Unjudged results are treated as zero.
            actual_gains.append(0)

        if result is not None:

            if result.get("language") == expected_language:
                language_matches += 1

    total_relevant = sum(
        1
        for grade in judgments.values()
        if grade >= 1
    )

    # Precision@5 lower bound
    precision = relevant / TOP_K

    # Judged coverage@5
    coverage = judged / TOP_K

    # Judged-pool recall@5
    recall = (
        relevant / total_relevant
        if total_relevant > 0
        else 0.0
    )

    # Mean Reciprocal Rank@5
    mrr = (
        1 / first_relevant_rank
        if first_relevant_rank > 0
        else 0.0
    )

    # Graded nDCG@5
    ideal_grades = sorted(
        judgments.values(),
        reverse=True
    )[:TOP_K]

    ideal_gains = [
        (2 ** grade) - 1
        for grade in ideal_grades
    ]

    dcg = sum(
        gain / math.log2(rank + 2)
        for rank, gain in enumerate(actual_gains)
    )

    idcg = sum(
        gain / math.log2(rank + 2)
        for rank, gain in enumerate(ideal_gains)
    )

    ndcg = (
        dcg / idcg
        if idcg > 0
        else 0.0
    )

    # Language compliance@5
    language_compliance = language_matches / TOP_K

    return {
        "judged_coverage_at_5": coverage,
        "precision_at_5_lower_bound": precision,
        "judged_pool_recall_at_5": recall,
        "mrr_at_5": mrr,
        "ndcg_at_5_lower_bound": ndcg,
        "language_compliance_at_5": language_compliance,
        "judged_at_5": judged,
        "unjudged_at_5": TOP_K - judged,
        "relevant_at_5": relevant,
        "total_judged_relevant": total_relevant,
    }


# ============================================================
# MAIN EXPERIMENT
# ============================================================

def main():

    print("=" * 70)
    print("URDU-ENGLISH SEARCH ENGINE")
    print("FOUR-METHOD ABLATION EXPERIMENT")
    print("=" * 70)

    # --------------------------------------------------------
    # Load input files
    # --------------------------------------------------------

    print("\nLoading benchmark and judgments...")

    queries = read_csv(QUERIES_FILE)

    review_rows = read_csv(JUDGMENTS_FILE)

    baseline_rows = read_csv(BASELINE_FILE)

    if len(queries) != 20:
        raise ValueError(
            f"Expected 20 queries, found {len(queries)}"
        )

    print("Benchmark queries:", len(queries))

    # --------------------------------------------------------
    # Validate judgments
    # --------------------------------------------------------

    judgments = defaultdict(dict)

    for row in review_rows:

        if row["review_status"] != "REVIEWED":
            raise ValueError(
                "Unreviewed judgment found."
            )

        query_id = row["query_id"]

        chunk_id = row["chunk_id"]

        grade = int(row["relevance_grade"])

        if grade not in (0, 1, 2):
            raise ValueError(
                f"Invalid relevance grade: {grade}"
            )

        if chunk_id in judgments[query_id]:
            raise ValueError(
                f"Duplicate judgment: {query_id}, {chunk_id}"
            )

        judgments[query_id][chunk_id] = grade

    total_judgments = sum(
        len(query_judgments)
        for query_judgments in judgments.values()
    )

    if total_judgments != 126:
        raise ValueError(
            f"Expected 126 judgments, found {total_judgments}"
        )

    print("Human-reviewed judgments:", total_judgments)

    # --------------------------------------------------------
    # Load corpus and BM25
    # --------------------------------------------------------

    print("\nLoading canonical corpus...")

    corpus = load_corpus_chunks()

    if len(corpus) != 805:
        raise ValueError(
            f"Expected 805 chunks, found {len(corpus)}"
        )

    print("Corpus chunks:", len(corpus))

    engine = BM25Search()

    engine.fit(corpus)

    print("BM25 index ready.")

    # --------------------------------------------------------
    # Run experiments
    # --------------------------------------------------------

    result_rows = []

    metric_rows = []

    print("\nRunning four methods...\n")

    for query_item in queries:

        query_id = query_item["query_id"]

        query = query_item["query"]

        category = query_item["category"]

        expected_language = (
            query_item["expected_target_language"]
        )

        method_results = get_method_results(
            engine,
            query
        )

        query_judgments = judgments[query_id]

        for method in METHODS:

            results = method_results[method][:TOP_K]

            metrics = calculate_metrics(
                results,
                query_judgments,
                expected_language
            )

            metric_rows.append({
                "query_id": query_id,
                "category": category,
                "method": method,
                **metrics,
            })

            for rank, result in enumerate(
                results,
                start=1
            ):

                chunk_id = result["chunk_id"]

                grade = query_judgments.get(chunk_id)

                document_title = result.get(
                    "document_title",
                    result.get("document_name", "")
                )

                result_rows.append({
                    "query_id": query_id,
                    "category": category,
                    "method": method,
                    "query": query,
                    "rank": rank,
                    "chunk_id": chunk_id,
                    "document_name": document_title,
                    "document_language": result.get(
                        "language",
                        ""
                    ),
                    "score": result.get(
                        "score",
                        result.get("raw_score", 0)
                    ),
                    "relevance_grade": (
                        grade if grade is not None else ""
                    ),
                    "judgment_status": (
                        "JUDGED"
                        if grade is not None
                        else "UNJUDGED"
                    ),
                })

        print(
            f"Completed {query_id}: {query}"
        )

    # --------------------------------------------------------
    # Save result-level and query-level metrics
    # --------------------------------------------------------

    print("\nSaving experiment results...")

    write_csv(
        OUTPUT_RESULTS,
        result_rows
    )

    write_csv(
        OUTPUT_METRICS,
        metric_rows
    )

    # --------------------------------------------------------
    # Calculate macro-average summary
    # --------------------------------------------------------

    metric_names = [
        "judged_coverage_at_5",
        "precision_at_5_lower_bound",
        "judged_pool_recall_at_5",
        "mrr_at_5",
        "ndcg_at_5_lower_bound",
        "language_compliance_at_5",
        "judged_at_5",
        "unjudged_at_5",
    ]

    summary_rows = []

    for method in METHODS:

        method_rows = [
            row
            for row in metric_rows
            if row["method"] == method
        ]

        summary = {
            "method": method,
            "query_count": len(method_rows),
        }

        for metric in metric_names:

            summary["mean_" + metric] = mean(
                float(row[metric])
                for row in method_rows
            )

        summary_rows.append(summary)

    write_csv(
        OUTPUT_SUMMARY,
        summary_rows
    )

    # --------------------------------------------------------
    # Combine historical Phase 2 baselines and new methods
    # --------------------------------------------------------

    comparison_rows = []

    for baseline in baseline_rows:

        comparison_rows.append(
            dict(baseline)
        )

    for summary in summary_rows:

        comparison_rows.append(
            dict(summary)
        )

    # FIXED:
    # write_csv now automatically includes the union
    # of columns from baseline and ablation rows.
    write_csv(
        OUTPUT_COMPARISON,
        comparison_rows
    )

    # --------------------------------------------------------
    # Display results
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("ABLATION EXPERIMENT COMPLETED")
    print("=" * 70)

    for row in summary_rows:

        print("\nMETHOD:", row["method"])

        print(
            "Precision@5:",
            round(
                row["mean_precision_at_5_lower_bound"],
                4
            )
        )

        print(
            "Judged-pool Recall@5:",
            round(
                row["mean_judged_pool_recall_at_5"],
                4
            )
        )

        print(
            "MRR@5:",
            round(
                row["mean_mrr_at_5"],
                4
            )
        )

        print(
            "nDCG@5:",
            round(
                row["mean_ndcg_at_5_lower_bound"],
                4
            )
        )

        print(
            "Language compliance:",
            round(
                row["mean_language_compliance_at_5"],
                4
            )
        )

        print(
            "Judged coverage:",
            round(
                row["mean_judged_coverage_at_5"],
                4
            )
        )

    # --------------------------------------------------------
    # Output files
    # --------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("GENERATED FILES")
    print("=" * 70)

    print(OUTPUT_RESULTS)
    print(OUTPUT_METRICS)
    print(OUTPUT_SUMMARY)
    print(OUTPUT_COMPARISON)

    print("\nAll four methods completed successfully.")


if __name__ == "__main__":
    main()
