
import pytest

from backend.app.retrieval.bm25_search import BM25Search


@pytest.fixture
def sample_documents():
    return [
        {
            "chunk_id": "chunk_1",
            "document_name": "ai.txt",
            "language": "english",
            "text": (
                "Artificial intelligence is transforming "
                "modern technology."
            )
        },
        {
            "chunk_id": "chunk_2",
            "document_name": "climate.txt",
            "language": "english",
            "text": (
                "Climate change affects the global environment."
            )
        },
        {
            "chunk_id": "chunk_3",
            "document_name": "urdu_ai.txt",
            "language": "urdu",
            "text": (
                "مصنوعی ذہانت جدید ٹیکنالوجی کو تبدیل کر رہی ہے۔"
            )
        },
        {
            "chunk_id": "chunk_4",
            "document_name": "urdu_education.txt",
            "language": "urdu",
            "text": "تعلیم علم حاصل کرنے کا اہم ذریعہ ہے۔"
        },
        {
            "chunk_id": "chunk_5",
            "document_name": "urdu_agriculture.txt",
            "language": "urdu",
            "text": "زراعت اور کھیتی انسانی زندگی کے لیے اہم ہیں۔"
        }
    ]


def test_bm25_index_creation(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    assert search_engine.bm25 is not None
    assert len(search_engine.documents) == 5


def test_english_keyword_search(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "artificial intelligence",
        top_k=3
    )

    assert len(results) > 0
    assert results[0]["chunk_id"] == "chunk_1"


def test_urdu_keyword_search(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "مصنوعی ذہانت",
        top_k=3
    )

    assert len(results) > 0
    assert results[0]["chunk_id"] == "chunk_3"


def test_empty_query(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    assert search_engine.search("") == []


def test_invalid_top_k(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    with pytest.raises(ValueError):
        search_engine.search("technology", top_k=0)


def test_search_before_index_creation():
    search_engine = BM25Search()

    with pytest.raises(RuntimeError):
        search_engine.search("artificial intelligence")


def test_empty_document_list():
    search_engine = BM25Search()

    with pytest.raises(ValueError):
        search_engine.fit([])


def test_search_returns_metadata(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search("artificial intelligence")

    assert "document_name" in results[0]
    assert "language" in results[0]
    assert "score" in results[0]


def test_roman_urdu_search_finds_english_document(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "masnooi zehanat",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert "chunk_1" in result_ids


def test_roman_urdu_search_finds_urdu_document(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "masnooi zehanat",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert "chunk_3" in result_ids


def test_mixed_roman_urdu_and_english_query(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "masnooi zehanat modern technology",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert "chunk_1" in result_ids


def test_roman_urdu_results_have_no_duplicate_chunks(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "masnooi zehanat",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert len(result_ids) == len(set(result_ids))


# ============================================================
# QUERY DETECTION TESTS
# ============================================================

@pytest.mark.parametrize(
    "query",
    [
        "ilm hasil karna kyun zaroori hai",
        "computer kaise kaam karta hai",
        "kheti aur zaraat mein kya farq hai",
        "masnooi zehanat kya hai",
    ]
)
def test_roman_urdu_detection(query):
    assert BM25Search.is_roman_urdu_query(query) is True


@pytest.mark.parametrize(
    "query",
    [
        "What is artificial intelligence?",
        "machine learning computer",
        "python programming",
        "internet",
    ]
)
def test_english_query_not_detected_as_roman_urdu(query):
    assert BM25Search.is_roman_urdu_query(query) is False


def test_roman_urdu_with_english_internet_term_is_detected():
    assert BM25Search.is_roman_urdu_query(
        "internet kya hai aur kaise kaam karta hai"
    ) is True


def test_ai_acronym_does_not_hide_roman_urdu_intent():
    assert BM25Search.is_roman_urdu_query("mujhe AI samjhao") is True
    assert BM25Search.is_roman_urdu_query("AI kis tarah kaam karti hai") is True
    assert BM25Search.is_roman_urdu_query("AI") is False


# ============================================================
# QUERY VARIANT TESTS
# ============================================================

def test_roman_urdu_generates_three_variants():
    variants = BM25Search.get_query_variants(
        "masnooi zehanat kya hai"
    )

    assert len(variants) == 3
    assert variants[0] == "masnooi zehanat kya hai"
    assert variants[1] == "artificial intelligence what"
    assert variants[2] == "مصنوعی ذہانت کیا ہے"


def test_v2_english_variant_contains_new_mappings():
    variants = BM25Search.get_query_variants(
        "ilm hasil karna kyun zaroori hai"
    )

    assert variants[1] == (
        "knowledge obtain do why necessary"
    )


def test_v2_computer_variant():
    variants = BM25Search.get_query_variants(
        "computer kaise kaam karta hai"
    )

    assert variants[1] == "computer how work does"
    assert variants[2] == "کمپیوٹر کیسے کام کرتا ہے"


def test_roman_urdu_phrase_mappings_are_used_in_variants():
    r03_variants = BM25Search.get_query_variants(
        "zaraat kya hai aur iski ahmiyat kya hai"
    )
    r05_variants = BM25Search.get_query_variants(
        "tajdeed pazeer tawanai kya hoti hai"
    )

    assert r03_variants == [
        "zaraat kya hai aur iski ahmiyat kya hai",
        "agriculture what and its importance what",
        "زراعت کیا ہے اور اس کی اہمیت کیا ہے",
    ]

    assert r05_variants == [
        "tajdeed pazeer tawanai kya hoti hai",
        "renewable energy what",
        "قابل تجدید توانائی کیا ہوتی ہے",
    ]

@pytest.mark.parametrize(
    ("query", "expected_variants"),
    [
        (
            "artificial intelligence kya hai",
            [
                "artificial intelligence kya hai",
                "artificial intelligence what",
                "artificial intelligence کیا ہے",
                "مصنوعی ذہانت کیا ہے",
            ],
        ),
        (
            "mujhe AI samjhao",
            [
                "mujhe AI samjhao",
                "explain artificial intelligence to me",
                "مجھے مصنوعی ذہانت سمجھاؤ",
            ],
        ),
        (
            "AI kis tarah kaam karti hai",
            [
                "AI kis tarah kaam karti hai",
                "artificial intelligence how work does",
                "مصنوعی ذہانت کس طرح کام کرتی ہے",
            ],
        ),
        (
            "computer kaise kaam karta hai",
            [
                "computer kaise kaam karta hai",
                "computer how work does",
                "کمپیوٹر کیسے کام کرتا ہے",
            ],
        ),
        (
            "pani ki ahmiyat kya hai",
            [
                "pani ki ahmiyat kya hai",
                "water of importance what",
                "پانی کی اہمیت کیا ہے",
            ],
        ),
    ],
)
def test_phase_one_roman_urdu_query_variants(query, expected_variants):
    assert BM25Search.get_query_variants(query) == expected_variants

def test_english_query_generates_one_variant():
    variants = BM25Search.get_query_variants(
        "What is artificial intelligence?"
    )

    assert variants == [
        "What is artificial intelligence?"
    ]


def test_empty_query_generates_no_variants():
    assert BM25Search.get_query_variants("") == []


# ============================================================
# NEW V2 RETRIEVAL TESTS
# ============================================================

def test_roman_urdu_education_search(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "taleem hasil karna",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert "chunk_4" in result_ids


def test_roman_urdu_agriculture_search(sample_documents):
    search_engine = BM25Search()
    search_engine.fit(sample_documents)

    results = search_engine.search(
        "kheti aur zaraat",
        top_k=5
    )

    result_ids = [result["chunk_id"] for result in results]

    assert "chunk_5" in result_ids
