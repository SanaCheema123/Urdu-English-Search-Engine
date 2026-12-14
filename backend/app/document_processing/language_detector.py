
import re


# Urdu Unicode character range
URDU_PATTERN = re.compile(
    r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]"
)

# English alphabet
ENGLISH_PATTERN = re.compile(
    r"[A-Za-z]"
)


def detect_language(text: str) -> str:
    """
    Detect whether text is Urdu, English,
    Mixed Urdu-English, Roman Urdu, or Unknown.
    """

    if not text or not text.strip():
        return "unknown"

    has_urdu = bool(URDU_PATTERN.search(text))
    has_english = bool(ENGLISH_PATTERN.search(text))

    if has_urdu and has_english:
        return "mixed"

    if has_urdu:
        return "urdu"

    if has_english:
        words = re.findall(r"[A-Za-z]+", text.lower())

        roman_urdu_words = {
            "hai", "hain", "ka", "ki", "ke",
            "ko", "se", "mein", "mera", "meri",
            "kya", "aur", "nahi", "nahin",
            "kaise", "kyun", "acha", "bohat",
            "mujhe", "tum", "hum", "chahiye"
        }

        if words and sum(
            word in roman_urdu_words for word in words
        ) / len(words) >= 0.3:
            return "roman_urdu"

        return "english"

    return "unknown"
