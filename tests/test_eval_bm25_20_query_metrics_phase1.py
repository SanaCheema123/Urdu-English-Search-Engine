import copy
import math

import pytest

from eval_bm25_20_query_metrics_phase1 import (
    APPENDED_R05_CANDIDATES,
    METHODS,
    ValidationError,
    aggregate_metrics,
    calculate_independently,
    calculate_metrics,
    ndcg_at_5,
    validate_phase1_data,
    verify_aggregate_averages,
    verify_metric_passes,
)


QUERY_IDS = (
    "R01", "R02", "R03", "R04", "R05",
    "U01", "U02", "U03", "U04", "U05",
    "E01", "E02", "E03", "E04", "E05",
    "C01", "C02", "C03", "C04", "C05",
)
CATEGORY_BY_PREFIX = {
    "R": "Roman Urdu",
    "U": "Urdu",
    "E": "English",
    "C": "Cross-lingual",
}
R05_NEW_IDS = (
    "ur_wiki_renewable_energy_chunk_2",
    "ur_wiki_renewable_energy_chunk_3",
    "ur_wiki_renewable_energy_chunk_4",
    "ur_wiki_renewable_energy_chunk_5",
)
REVIEW_FIELDS = (
    "query_id", "category", "query", "query_language",
    "expected_target_language", "chunk_id", "document_name",
    "document_language", "language_match", "original_rank",
    "original_score", "expanded_rank", "expanded_score",
    "methods_and_ranks", "relevance_grade", "review_status",
    "reviewer_note", "text",
)


def make_full_fixture():
    benchmark = []
    for query_id in QUERY_IDS:
        category = CATEGORY_BY_PREFIX[query_id[0]]
        query = (
            "tajdeed pazeer tawanai kya hoti hai"
            if query_id == "R05"
            else "fixture query {}".format(query_id)
        )
        language = (
            "Roman Urdu" if category == "Roman Urdu"
            else "ur" if category in {"Urdu", "Cross-lingual"}
            else "en"
        )
        target = (
            "ur" if category in {"Roman Urdu", "Urdu"}
            else "en" if category == "English"
            else "en"
        )
        benchmark.append({
            "query_id": query_id,
            "category": category,
            "query": query,
            "query_language": language,
            "expected_target_language": target,
            "review_status": "NOT_EVALUATED",
        })

    benchmark_by_id = {row["query_id"]: row for row in benchmark}
    original_review = []
    for query_id in QUERY_IDS:
        count = 10 if query_id in {"R01", "R02"} else 5
        for index in range(count):
            if query_id == "R05":
                chunk_id = (
                    "ur_wiki_renewable_energy_chunk_1"
                    if index == 0
                    else "fixture_R05_existing_{}".format(index)
                )
                grade = "2" if index == 0 else "0"
            else:
                chunk_id = "fixture_{}_{}".format(query_id, index)
                grade = "2" if index == 0 else "1" if index == 1 else "0"
            query = benchmark_by_id[query_id]
            row = {field: "" for field in REVIEW_FIELDS}
            row.update({
                "query_id": query_id,
                "category": query["category"],
                "query": query["query"],
                "query_language": query["query_language"],
                "expected_target_language": query["expected_target_language"],
                "chunk_id": chunk_id,
                "document_name": "fixture",
                "document_language": query["expected_target_language"],
                "language_match": "yes",
                "original_rank": "4",
                "expanded_rank": "5",
                "relevance_grade": grade,
                "review_status": "REVIEWED",
                "reviewer_note": "fixture",
                "text": "fixture text",
            })
            original_review.append(row)

    phase1_review = copy.deepcopy(original_review)
    for index, chunk_id in enumerate(R05_NEW_IDS, start=2):
        query = benchmark_by_id["R05"]
        row = {field: "" for field in REVIEW_FIELDS}
        row.update({
            "query_id": "R05",
            "category": query["category"],
            "query": query["query"],
            "query_language": query["query_language"],
            "expected_target_language": query["expected_target_language"],
            "chunk_id": chunk_id,
            "document_name": "renewable fixture",
            "document_language": "ur",
            "language_match": "yes",
            "expanded_rank": str(index),
            "relevance_grade": "1",
            "review_status": "REVIEWED",
            "reviewer_note": "approved fixture",
            "text": "renewable energy fixture",
        })
        phase1_review.append(row)

    retrieval = []
    summary = []
    for query in benchmark:
        query_id = query["query_id"]
        candidates = [
            row["chunk_id"]
            for row in original_review
            if row["query_id"] == query_id
        ][:5]
        for method in METHODS:
            no_results = (
                method == "Original BM25"
                and query_id in {"R03", "R04", "R05"}
            )
            if query_id == "R05" and method == "Expanded BM25":
                result_ids = [
                    "ur_wiki_renewable_energy_chunk_1",
                    *R05_NEW_IDS,
                ]
            else:
                result_ids = [] if no_results else candidates
            for rank, chunk_id in enumerate(result_ids, start=1):
                retrieval.append({
                    "query_id": query_id,
                    "category": query["category"],
                    "query": query["query"],
                    "method": method,
                    "rank": str(rank),
                    "chunk_id": chunk_id,
                    "score": str(10 - rank),
                })
            summary.append({
                "query_id": query_id,
                "category": query["category"],
                "method": method,
                "retrieved_count": str(len(result_ids)),
                "no_results": "yes" if not result_ids else "no",
            })

    return benchmark, summary, retrieval, phase1_review, original_review


def test_full_phase1_fixture_validates_with_new_r05_judgments():
    benchmark, summary, retrieval, review, original = make_full_fixture()

    result = validate_phase1_data(
        benchmark, summary, retrieval, review, original
    )

    assert result["benchmark_count"] == 20
    assert result["summary_count"] == 40
    assert result["retrieval_count"] == 185
    assert result["review_count"] == 114
    assert all(
        result["judgment_map"][("R05", chunk_id)]["relevance_grade"] == "1"
        for chunk_id in APPENDED_R05_CANDIDATES
    )


def test_metrics_use_phase1_retrieval_ranks_not_stale_review_ranks():
    benchmark = [{
        "query_id": "R05",
        "category": "Roman Urdu",
        "query": "fixture",
    }]
    review = []
    for chunk_id, grade, stale_rank in (
        ("grade2", "2", "1"),
        ("grade1", "1", "2"),
        ("grade0", "0", "3"),
        ("other0", "0", "4"),
        ("last0", "0", "5"),
    ):
        review.append({
            "query_id": "R05",
            "chunk_id": chunk_id,
            "relevance_grade": grade,
            "expanded_rank": stale_rank,
            "original_rank": "",
            "category": "Roman Urdu",
            "query": "fixture",
        })
    retrieval = [
        {
            "query_id": "R05",
            "method": "Expanded BM25",
            "rank": str(rank),
            "chunk_id": chunk_id,
            "score": "1",
        }
        for rank, chunk_id in enumerate(
            ("grade0", "grade2", "grade1", "other0", "last0"),
            start=1,
        )
    ]

    metrics = calculate_metrics(benchmark, review, retrieval)
    expanded = next(row for row in metrics if row["method"] == "Expanded BM25")

    expected_ndcg = (
        3 / math.log2(3) + 1 / math.log2(4)
    ) / (
        3 + 1 / math.log2(3)
    )
    assert expanded["precision_at_5"] == pytest.approx(0.4)
    assert expanded["judged_pool_recall_at_5"] == pytest.approx(1.0)
    assert expanded["reciprocal_rank"] == pytest.approx(0.5)
    assert expanded["ndcg_at_5"] == pytest.approx(expected_ndcg)


def test_zero_result_query_method_has_zero_metrics():
    benchmark, _, _, review, _ = make_full_fixture()
    metrics = calculate_metrics(benchmark, review, [])

    for row in metrics:
        assert row["retrieved_count"] == 0
        assert row["precision_at_5"] == 0.0
        assert row["judged_pool_recall_at_5"] == 0.0
        assert row["reciprocal_rank"] == 0.0
        assert row["ndcg_at_5"] == 0.0


def test_ndcg_uses_graded_gain_and_log_discount():
    actual = ndcg_at_5([0, 2, 1], [2, 1, 0])
    expected = (
        3 / math.log2(3) + 1 / math.log2(4)
    ) / (
        3 + 1 / math.log2(3)
    )

    assert actual == pytest.approx(expected)


def test_primary_and_independent_metric_passes_match():
    benchmark, _, retrieval, review, _ = make_full_fixture()

    primary = calculate_metrics(benchmark, review, retrieval)
    independent = calculate_independently(benchmark, review, retrieval)

    verify_metric_passes(primary, independent)
    assert len(primary) == 40


def test_new_r05_judgments_are_included_in_metrics_and_aggregates():
    benchmark, _, retrieval, review, _ = make_full_fixture()

    per_query = calculate_metrics(benchmark, review, retrieval)
    r05_expanded = next(
        row for row in per_query
        if row["query_id"] == "R05" and row["method"] == "Expanded BM25"
    )
    summary, category = aggregate_metrics(per_query)
    verify_aggregate_averages(per_query, summary, category)

    assert r05_expanded["judged_relevant_count"] == 5
    assert r05_expanded["relevant_in_top5"] == 5
    assert r05_expanded["precision_at_5"] == 1.0
    assert len(summary) == 2
    assert len(category) == 8


def test_missing_judgment_is_rejected():
    benchmark, summary, retrieval, review, original = make_full_fixture()
    retrieval = copy.deepcopy(retrieval)
    retrieval[0]["chunk_id"] = "missing_judgment"

    with pytest.raises(ValidationError, match="no judgment"):
        validate_phase1_data(
            benchmark, summary, retrieval, review, original
        )


def test_duplicate_retrieval_key_is_rejected():
    benchmark, summary, retrieval, review, original = make_full_fixture()
    retrieval = copy.deepcopy(retrieval)
    retrieval[1] = dict(retrieval[0])

    with pytest.raises(ValidationError, match="Duplicate retrieval"):
        validate_phase1_data(
            benchmark, summary, retrieval, review, original
        )


def test_duplicate_judgment_key_is_rejected():
    benchmark, summary, retrieval, review, original = make_full_fixture()
    review = copy.deepcopy(review)
    review.append(dict(review[0]))

    with pytest.raises(ValidationError, match="duplicate query/chunk"):
        validate_phase1_data(
            benchmark, summary, retrieval, review, original
        )
