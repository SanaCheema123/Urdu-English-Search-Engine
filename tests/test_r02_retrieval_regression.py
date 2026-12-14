import pytest

from backend.app.document_processing.roman_urdu_normalizer import (
    normalize_roman_urdu,
    normalize_roman_urdu_to_urdu_v2,
)
from backend.app.retrieval.bm25_search import BM25Search
from backend.app.retrieval.corpus_loader import load_corpus_chunks
from backend.evaluation.run_ablation_phase3 import get_method_results


R02_QUERY = "internet kya hai aur kaise kaam karta hai"
R02_URDU_VARIANT = (
    "\u0627\u0646\u0679\u0631\u0646\u06cc\u0679 "
    "\u06a9\u06cc\u0627 \u06c1\u06d2 "
    "\u0627\u0648\u0631 "
    "\u06a9\u06cc\u0633\u06d2 "
    "\u06a9\u0627\u0645 "
    "\u06a9\u0631\u062a\u0627 "
    "\u06c1\u06d2"
)


@pytest.fixture(scope="module")
def canonical_search_engine():
    engine = BM25Search()
    engine.fit(load_corpus_chunks())
    return engine


def test_r02_roman_urdu_normalization_and_variants():
    assert normalize_roman_urdu(R02_QUERY) == (
        "internet what and how work does"
    )
    assert normalize_roman_urdu_to_urdu_v2(R02_QUERY) == R02_URDU_VARIANT
    assert BM25Search.get_query_variants(R02_QUERY) == [
        R02_QUERY,
        "internet what and how work does",
        R02_URDU_VARIANT,
    ]


def test_r02_canonical_bm25_search_is_deterministic(canonical_search_engine):
    first = canonical_search_engine.search(R02_QUERY, top_k=5)
    second = canonical_search_engine.search(R02_QUERY, top_k=5)

    assert [row["chunk_id"] for row in first] == [
        "en_wiki_internet_chunk_38",
        "en_wiki_internet_chunk_31",
        "ur_wiki_internet_chunk_11",
        "ur_wiki_internet_chunk_1",
        "ur_wiki_internet_chunk_10",
    ]
    assert [row["chunk_id"] for row in second] == [
        row["chunk_id"] for row in first
    ]
    assert [row["score"] for row in second] == [
        row["score"] for row in first
    ]


def test_r02_retrieval_results_include_chunk_metadata(canonical_search_engine):
    results = canonical_search_engine.search(R02_QUERY, top_k=5)

    required_fields = {
        "chunk_id",
        "document_name",
        "language",
        "text",
        "score",
        "pair_id",
        "topic_id",
        "chunk_index",
    }
    assert len(results) == 5
    for result in results:
        assert required_fields <= result.keys()
        assert result["chunk_id"]
        assert result["language"] in {"en", "ur"}
        assert isinstance(result["text"], str)
        assert isinstance(result["score"], float)


def test_r02_current_rrf_and_urdu_only_have_documented_top_fives(
    canonical_search_engine,
):
    method_results = get_method_results(canonical_search_engine, R02_QUERY)

    current_rrf_ids = [
        row["chunk_id"] for row in method_results["A_Current_RRF"]
    ]
    urdu_only_ids = [
        row["chunk_id"] for row in method_results["B_Urdu_Only"]
    ]

    assert current_rrf_ids == [
        "en_wiki_internet_chunk_38",
        "en_wiki_internet_chunk_31",
        "ur_wiki_internet_chunk_11",
        "ur_wiki_internet_chunk_1",
        "ur_wiki_internet_chunk_10",
    ]
    assert urdu_only_ids == [
        "ur_wiki_internet_chunk_11",
        "ur_wiki_computer_chunk_5",
        "ur_wiki_science_chunk_42",
        "ur_wiki_internet_chunk_10",
        "ur_wiki_internet_chunk_1",
    ]
    assert "en_wiki_internet_chunk_38" in current_rrf_ids
    assert "en_wiki_internet_chunk_31" in current_rrf_ids
    assert "en_wiki_internet_chunk_38" not in urdu_only_ids
    assert "en_wiki_internet_chunk_31" not in urdu_only_ids
