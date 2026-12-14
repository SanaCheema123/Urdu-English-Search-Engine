
from backend.app.document_processing.text_normalizer import normalize_text


def test_empty_text():
    assert normalize_text("") == ""


def test_english_lowercase():
    assert normalize_text("ARTIFICIAL INTELLIGENCE") == (
        "artificial intelligence"
    )


def test_extra_spaces():
    assert normalize_text("Hello     World") == "hello world"


def test_urdu_character_normalization():
    assert normalize_text("كتاب") == "کتاب"


def test_urdu_tatweel_removal():
    assert normalize_text("ســــلام") == "سلام"


def test_urdu_diacritics_removal():
    assert normalize_text("مُحَمَّد") == "محمد"


def test_mixed_language():
    result = normalize_text(
        "HELLO دنیا"
    )

    assert result == "hello دنیا"
