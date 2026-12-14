
from backend.app.document_processing.language_detector import detect_language


def test_english():
    assert detect_language(
        "Artificial Intelligence is useful."
    ) == "english"


def test_urdu():
    assert detect_language(
        "مصنوعی ذہانت بہت مفید ہے۔"
    ) == "urdu"


def test_mixed():
    assert detect_language(
        "Artificial Intelligence مصنوعی ذہانت ہے"
    ) == "mixed"


def test_roman_urdu():
    assert detect_language(
        "Mujhe semantic search chahiye"
    ) == "roman_urdu"


def test_empty():
    assert detect_language("") == "unknown"


def test_unknown():
    assert detect_language("12345 !!!") == "unknown"
