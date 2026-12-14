
from backend.app.document_processing.roman_urdu_normalizer import (
    normalize_roman_urdu,
    normalize_roman_urdu_to_urdu,
    normalize_roman_urdu_to_urdu_v2,
)


# ============================================================
# EXISTING ENGLISH NORMALIZER TESTS
# ============================================================

def test_empty_text():
    assert normalize_roman_urdu("") == ""


def test_english_lowercase():
    assert normalize_roman_urdu("ARTIFICIAL INTELLIGENCE") == (
        "artificial intelligence"
    )


def test_basic_roman_urdu():
    result = normalize_roman_urdu(
        "AI aur machine learning sehat mein"
    )

    assert result == "ai and machine learning health in"


def test_roman_urdu_word_mapping():
    result = normalize_roman_urdu(
        "Masnooi Zehanat aur Taleem"
    )

    assert result == "artificial intelligence and education"


def test_mixed_language_query():
    result = normalize_roman_urdu(
        "machine learning computer ko data se seekhne mein madad karti hai"
    )

    assert result == (
        "machine learning computer to data from learn in help does"
    )


def test_capitalization():
    result = normalize_roman_urdu(
        "SEHAT AUR TALEEM"
    )

    assert result == "health and education"


def test_unknown_english_words_preserved():
    result = normalize_roman_urdu(
        "python programming artificial intelligence"
    )

    assert result == "python programming artificial intelligence"


# ============================================================
# V1 URDU NORMALIZER TESTS
# ============================================================

def test_urdu_script_conversion():
    result = normalize_roman_urdu_to_urdu(
        "masnooi zehanat aur sehat"
    )

    assert result == "مصنوعی ذہانت اور صحت"


def test_urdu_conversion_preserves_english_terms():
    result = normalize_roman_urdu_to_urdu(
        "machine learning computer"
    )

    assert result == "machine learning computer"


def test_urdu_conversion_mixed_query():
    result = normalize_roman_urdu_to_urdu(
        "machine learning sehat mein"
    )

    assert result == "machine learning صحت میں"


def test_urdu_conversion_empty_text():
    assert normalize_roman_urdu_to_urdu("") == ""


# ============================================================
# V2 URDU NORMALIZER TESTS
# ============================================================

def test_v2_ai_conversion():
    result = normalize_roman_urdu_to_urdu_v2(
        "masnooi zehanat kya hai"
    )

    assert result == "مصنوعی ذہانت کیا ہے"


def test_v2_education_conversion():
    result = normalize_roman_urdu_to_urdu_v2(
        "taleem ka kya matlab hai"
    )

    assert result == "تعلیم کا کیا مطلب ہے"


def test_v2_computer_conversion():
    result = normalize_roman_urdu_to_urdu_v2(
        "computer kaise kaam karta hai"
    )

    assert result == "کمپیوٹر کیسے کام کرتا ہے"


def test_v2_agriculture_conversion():
    result = normalize_roman_urdu_to_urdu_v2(
        "kheti aur zaraat mein kya farq hai"
    )

    assert result == "کھیتی اور زراعت میں کیا فرق ہے"


def test_v2_preserves_unknown_english_terms():
    result = normalize_roman_urdu_to_urdu_v2(
        "medical treatment ki ahmiyat"
    )

    assert result == "medical treatment کی اہمیت"


def test_v2_empty_text():
    assert normalize_roman_urdu_to_urdu_v2("") == ""


def test_iski_english_normalization():
    assert normalize_roman_urdu("iski") == "its"


def test_iski_urdu_normalization():
    assert normalize_roman_urdu_to_urdu_v2("iski") == "اس کی"


def test_iski_v1_urdu_normalization():
    assert normalize_roman_urdu_to_urdu("iski") == "اس کی"


def test_iski_mapping_preserves_related_token_mappings():
    query = "is ki ka ke ahmiyat"

    assert normalize_roman_urdu(query) == "is of of of importance"
    assert normalize_roman_urdu_to_urdu_v2(query) == (
        "is کی کا کے اہمیت"
    )


def test_tajdeed_pazeer_english_phrase_normalization():
    assert normalize_roman_urdu("tajdeed pazeer") == "renewable"


def test_tajdeed_pazeer_urdu_phrase_normalization():
    assert normalize_roman_urdu_to_urdu_v2(
        "tajdeed pazeer"
    ) == "قابل تجدید"


def test_tajdeed_pazeer_v1_urdu_phrase_normalization():
    assert normalize_roman_urdu_to_urdu(
        "tajdeed pazeer"
    ) == "قابل تجدید"


def test_mixed_renewable_energy_query_normalization():
    query = "tajdeed pazeer tawanai kya hoti hai"

    assert normalize_roman_urdu(query) == "renewable energy what"
    assert normalize_roman_urdu_to_urdu_v2(query) == (
        "قابل تجدید توانائی کیا ہوتی ہے"
    )


def test_phrase_matching_is_case_insensitive():
    assert normalize_roman_urdu("TAJDEED PaZeEr") == "renewable"
    assert normalize_roman_urdu_to_urdu_v2(
        "TAJDEED PaZeEr"
    ) == "قابل تجدید"


def test_phrase_matching_handles_multiple_spaces():
    assert normalize_roman_urdu("tajdeed   pazeer") == "renewable"
    assert normalize_roman_urdu_to_urdu_v2(
        "tajdeed    pazeer"
    ) == "قابل تجدید"


def test_phrase_matching_does_not_replace_partial_words():
    query = "xtajdeed pazeer tajdeed pazeerx tajdeedpazeer"

    assert normalize_roman_urdu(query) == query
    assert normalize_roman_urdu_to_urdu_v2(query) == query


def test_phrase_normalization_preserves_unknown_tokens_and_order():
    query = "before tajdeed pazeer unknownword after"

    assert normalize_roman_urdu(query) == (
        "before renewable unknownword after"
    )
    assert normalize_roman_urdu_to_urdu_v2(query) == (
        "before قابل تجدید unknownword after"
    )



def test_phase_one_targeted_phrase_and_token_mappings():
    assert normalize_roman_urdu("pani ahmiyat kis tarah") == (
        "water importance how"
    )
    assert normalize_roman_urdu("mujhe samjhao") == "explain to me"
    assert normalize_roman_urdu("samjhao") == "explain"
    assert normalize_roman_urdu("karti hai") == "does"

    assert normalize_roman_urdu_to_urdu_v2("pani ahmiyat kis tarah") == (
        "\u067e\u0627\u0646\u06cc \u0627\u06c1\u0645\u06cc\u062a \u06a9\u0633 \u0637\u0631\u062d"
    )
    assert normalize_roman_urdu_to_urdu_v2("mujhe samjhao") == (
        "\u0645\u062c\u06be\u06d2 \u0633\u0645\u062c\u06be\u0627\u0624"
    )
    assert normalize_roman_urdu_to_urdu_v2("samjhao") == "\u0633\u0645\u062c\u06be\u0627\u0624"
    assert normalize_roman_urdu_to_urdu_v2("karti hai") == (
        "\u06a9\u0631\u062a\u06cc \u06c1\u06d2"
    )


def test_phase_one_ai_phrase_expands_without_translating_unknown_words():
    assert normalize_roman_urdu("mujhe AI samjhao") == (
        "explain artificial intelligence to me"
    )
    assert normalize_roman_urdu_to_urdu_v2("mujhe AI samjhao") == (
        "\u0645\u062c\u06be\u06d2 \u0645\u0635\u0646\u0648\u0639\u06cc "
        "\u0630\u06c1\u0627\u0646\u062a \u0633\u0645\u062c\u06be\u0627\u0624"
    )
    assert normalize_roman_urdu("medical treatment") == "medical treatment"
