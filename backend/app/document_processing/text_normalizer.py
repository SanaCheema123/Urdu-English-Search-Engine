
import re
import unicodedata


def normalize_text(text: str) -> str:
    """
    Normalize Urdu and English text for retrieval.

    Original source text should always be preserved separately.
    """

    if not text:
        return ""

    # Unicode normalization
    text = unicodedata.normalize("NFC", text)

    # Remove Urdu/Arabic diacritical marks
    text = re.sub(
        r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]",
        "",
        text
    )

    # Remove Arabic tatweel (letter elongation)
    text = text.replace("\u0640", "")

    # Normalize Arabic character variants to Urdu forms
    character_map = {
        "ي": "ی",
        "ى": "ی",
        "ك": "ک",
        "أ": "ا",
        "إ": "ا",
        "ٱ": "ا",
    }

    text = text.translate(
        str.maketrans(character_map)
    )

    # Lowercase English text
    text = text.lower()

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    return text.strip()
