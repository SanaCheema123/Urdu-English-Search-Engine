
import re


# ============================================================
# ROMAN URDU -> ENGLISH DICTIONARY
# Expanded mappings for BM25 query variants.
# ============================================================

ROMAN_URDU_DICTIONARY = {
    "aur": "and",
    "iski": "its",
    "sehat": "health",
    "taleem": "education",
    "mein": "in",
    "kaise": "how",
    "kya": "what",
    "madad": "help",
    "seekhna": "learn",
    "seekhne": "learn",
    "istemal": "use",
    "hoti": "",
    "hota": "",
    "hain": "are",
    "hai": "",
    "karna": "do",
    "karti": "does",
    "karta": "does",
    "computer": "computer",
    "data": "data",
    "masnooi": "artificial",
    "zehanat": "intelligence",
    "machine": "machine",
    "learning": "learning",
    "ko": "to",
    "se": "from",
    "par": "on",

    # Additional V2 vocabulary
    "ilm": "knowledge",
    "hasil": "obtain",
    "zaroori": "necessary",
    "zaroorat": "need",
    "kyun": "why",
    "ka": "of",
    "ki": "of",
    "ke": "of",
    "matlab": "meaning",
    "ahmiyat": "importance",
    "zaraat": "agriculture",
    "kheti": "farming",
    "tawanai": "energy",
    "kaam": "work",
    "farq": "difference",
    "kar": "do",
    "kiya": "what",
}

ROMAN_URDU_PHRASES = {
    ("tajdeed", "pazeer"): "renewable",
    ("mujhe", "samjhao"): "explain to me",
    ("mujhe", "ai", "samjhao"): "explain artificial intelligence to me",
    ("kis", "tarah"): "how",
    ("karti", "hai"): "does",
}

ROMAN_URDU_DICTIONARY.update({"pani": "water", "samjhao": "explain"})


# ============================================================
# ROMAN URDU -> URDU SCRIPT DICTIONARY (V2)
# ============================================================

ROMAN_URDU_TO_URDU = {
    "masnooi": "مصنوعی",
    "zehanat": "ذہانت",
    "iski": "اس کی",
    "kya": "کیا",
    "hai": "ہے",
    "ka": "کا",
    "ki": "کی",
    "ke": "کے",
    "matlab": "مطلب",
    "taleem": "تعلیم",
    "sehat": "صحت",
    "aur": "اور",
    "zaroorat": "ضرورت",
    "ahmiyat": "اہمیت",
    "zaraat": "زراعت",
    "kheti": "کھیتی",
    "tawanai": "توانائی",
    "computer": "کمپیوٹر",
    "hota": "ہوتا",
    "hoti": "ہوتی",
    "hain": "ہیں",
    "mein": "میں",
    "kaise": "کیسے",
    "kyun": "کیوں",
    "kiya": "کیا",
    "karna": "کرنا",
    "kar": "کر",
    "ilm": "علم",
    "hasil": "حاصل",
    "zaroori": "ضروری",
    "kaam": "کام",
    "karta": "کرتا",
    "farq": "فرق",
    "internet": "انٹرنیٹ",
    "hayatiyat": "حیاتیات",
    "parhaya": "پڑھایا",
    "jata": "جاتا",
}

ROMAN_URDU_TO_URDU_PHRASES = {
    ("mujhe", "samjhao"): "مجھے سمجھاؤ",
    ("mujhe", "ai", "samjhao"): "مجھے مصنوعی ذہانت سمجھاؤ",
    ("kis", "tarah"): "کس طرح",
    ("karti", "hai"): "کرتی ہے",
    ("tajdeed", "pazeer"): "قابل تجدید",
}

ROMAN_URDU_TO_URDU.update({"pani": "پانی", "samjhao": "سمجھاؤ"})


# ============================================================
# COMMON TOKENIZER
# ============================================================

def _tokenize_roman_urdu(text: str) -> list[str]:
    """Extract lowercase Roman Urdu and English tokens."""

    if not isinstance(text, str) or not text.strip():
        return []

    return re.findall(r"[a-z0-9]+", text.lower())


def _normalize_tokens_with_phrases(
    words: list[str],
    token_mapping: dict[str, str],
    phrase_mapping: dict[tuple[str, ...], str],
    preserved_tokens: frozenset[str] = frozenset(),
) -> list[str]:
    """Apply phrase mappings before falling back to individual tokens."""

    phrases = sorted(
        phrase_mapping.items(),
        key=lambda item: len(item[0]),
        reverse=True,
    )
    normalized_words = []
    index = 0

    while index < len(words):
        for phrase, normalized_phrase in phrases:
            phrase_end = index + len(phrase)
            if tuple(words[index:phrase_end]) == phrase:
                normalized_words.append(normalized_phrase)
                index = phrase_end
                break
        else:
            word = words[index]
            normalized_word = (
                word
                if word in preserved_tokens
                else token_mapping.get(word, word)
            )

            if normalized_word:
                normalized_words.append(normalized_word)

            index += 1

    return normalized_words


# ============================================================
# ROMAN URDU -> ENGLISH NORMALIZER
# ============================================================

def normalize_roman_urdu(text: str) -> str:
    """Convert recognized Roman Urdu words into English equivalents."""

    if not isinstance(text, str) or not text.strip():
        return ""

    words = _tokenize_roman_urdu(text)
    normalized_words = _normalize_tokens_with_phrases(
        words,
        ROMAN_URDU_DICTIONARY,
        ROMAN_URDU_PHRASES,
    )

    return " ".join(normalized_words)


# ============================================================
# ROMAN URDU -> URDU NORMALIZER (V1)
# ============================================================

def normalize_roman_urdu_to_urdu(text: str) -> str:
    """
    V1 normalizer.

    Preserves the English technical word 'computer'
    for compatibility with existing V1 tests.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    words = _tokenize_roman_urdu(text)
    normalized_words = _normalize_tokens_with_phrases(
        words,
        ROMAN_URDU_TO_URDU,
        ROMAN_URDU_TO_URDU_PHRASES,
        preserved_tokens=frozenset({"computer"}),
    )

    return " ".join(normalized_words)


# ============================================================
# ROMAN URDU -> URDU NORMALIZER (V2)
# ============================================================

def normalize_roman_urdu_to_urdu_v2(text: str) -> str:
    """
    V2 normalizer.

    Uses the Urdu-script token and phrase mappings.
    Unknown English and technical terms are preserved.
    """

    if not isinstance(text, str) or not text.strip():
        return ""

    words = _tokenize_roman_urdu(text)
    normalized_words = _normalize_tokens_with_phrases(
        words,
        ROMAN_URDU_TO_URDU,
        ROMAN_URDU_TO_URDU_PHRASES,
    )

    return " ".join(normalized_words)
