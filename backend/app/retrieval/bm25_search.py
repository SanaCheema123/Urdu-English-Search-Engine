
import re
from rank_bm25 import BM25Okapi

from backend.app.document_processing.roman_urdu_normalizer import (
    ROMAN_URDU_DICTIONARY,
    ROMAN_URDU_PHRASES,
    ROMAN_URDU_TO_URDU,
    ROMAN_URDU_TO_URDU_PHRASES,
    normalize_roman_urdu,
    normalize_roman_urdu_to_urdu_v2,
)


class BM25Search:
    """
    BM25 retrieval for English, Urdu, Roman Urdu and mixed queries.

    Roman Urdu queries are expanded into:
    1. Original query
    2. English-normalized query
    3. Urdu-script normalized query
    4. Urdu-translated technical-term query

    All ranked lists are merged using Reciprocal Rank Fusion.
    """

    ENGLISH_TERMS = {
        "computer",
        "data",
        "machine",
        "learning",
        "python",
        "artificial",
        "intelligence",
        "internet",
        "ai",
    }

    ACRONYM_EXPANSIONS = {
        "ai": ("artificial intelligence", "مصنوعی ذہانت"),
    }

    # English technical terms -> Urdu script.
    # These mappings are used only for query expansion.
    ENGLISH_TO_URDU_TERMS = {
        "artificial": "مصنوعی",
        "intelligence": "ذہانت",
        "computer": "کمپیوٹر",
        "data": "ڈیٹا",
        "machine": "مشین",
        "learning": "لرننگ",
        "python": "پائتھن",
    }

    RRF_K = 60

    def __init__(self):
        self.documents = []
        self.tokenized_documents = []
        self.bm25 = None

    @staticmethod
    def tokenize(text: str) -> list[str]:
        """Tokenize English, numbers and Urdu-script text."""

        if not isinstance(text, str) or not text.strip():
            return []

        return re.findall(
            r"[A-Za-z0-9_]+|[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]+",
            text.lower(),
        )

    @staticmethod
    def is_roman_urdu_query(query: str) -> bool:
        """Detect Roman Urdu words without misclassifying English queries."""

        if not isinstance(query, str) or not query.strip():
            return False

        words = re.findall(r"[a-z0-9]+", query.lower())

        recognized_words = (
            set(ROMAN_URDU_DICTIONARY)
            | set(ROMAN_URDU_TO_URDU)
            | {token for phrase in ROMAN_URDU_PHRASES for token in phrase}
            | {token for phrase in ROMAN_URDU_TO_URDU_PHRASES for token in phrase}
        )

        return any(
            word in recognized_words
            and word not in BM25Search.ENGLISH_TERMS
            for word in words
        )

    @staticmethod
    def _expand_acronyms(query: str, *, urdu: bool = False) -> str:
        """Expand known acronyms only in generated Roman Urdu variants."""
        for acronym, (english, urdu_script) in BM25Search.ACRONYM_EXPANSIONS.items():
            replacement = urdu_script if urdu else english
            query = re.sub(
                rf"(?<![A-Za-z0-9_]){re.escape(acronym)}(?![A-Za-z0-9_])",
                replacement,
                query,
                flags=re.IGNORECASE,
            )
        return query

    @staticmethod
    def get_query_variants(query: str) -> list[str]:
        """
        Generate multiple representations of Roman Urdu queries.

        English-only and Urdu-only queries retain their original
        single-query behaviour.
        """

        if not isinstance(query, str) or not query.strip():
            return []

        variants = [query]

        if BM25Search.is_roman_urdu_query(query):

            # Variant 1: English-normalized Roman Urdu.
            english_variant = BM25Search._expand_acronyms(
                normalize_roman_urdu(query)
            )

            # Variant 2: Urdu-script Roman Urdu.
            urdu_variant = BM25Search._expand_acronyms(
                normalize_roman_urdu_to_urdu_v2(query),
                urdu=True,
            )

            variants.extend([
                english_variant,
                urdu_variant,
            ])

            # Variant 3: Translate preserved English technical
            # terms into Urdu while keeping existing Urdu tokens.
            translated_tokens = [
                BM25Search.ENGLISH_TO_URDU_TERMS.get(
                    token,
                    token,
                )
                for token in BM25Search.tokenize(urdu_variant)
            ]

            translated_variant = " ".join(translated_tokens)

            if translated_variant != urdu_variant:
                variants.append(translated_variant)

        # Remove empty and duplicate variants while preserving order.
        unique_variants = []
        seen = set()

        for variant in variants:
            variant = variant.strip()

            if variant and variant not in seen:
                seen.add(variant)
                unique_variants.append(variant)

        return unique_variants

    def fit(self, documents: list[dict]):
        """Validate documents and build the BM25 index."""

        if not isinstance(documents, list) or not documents:
            raise ValueError("Documents must be a non-empty list")

        required_fields = {
            "chunk_id",
            "document_name",
            "language",
            "text",
        }

        validated_documents = []
        seen_chunk_ids = set()

        for document in documents:

            if not isinstance(document, dict):
                raise ValueError(
                    "Each document must be a dictionary"
                )

            if not required_fields.issubset(document):
                raise ValueError(
                    "A document is missing required fields"
                )

            for field in (
                "chunk_id",
                "document_name",
                "language",
            ):
                if (
                    not isinstance(document[field], str)
                    or not document[field].strip()
                ):
                    raise ValueError(
                        f"{field} must be a non-empty string"
                    )

            if not isinstance(document["text"], str):
                raise ValueError(
                    "Document text must be a string"
                )

            chunk_id = document["chunk_id"]

            if chunk_id in seen_chunk_ids:
                raise ValueError(
                    f"Duplicate chunk_id: {chunk_id}"
                )

            seen_chunk_ids.add(chunk_id)

            tokens = self.tokenize(document["text"])

            if not tokens:
                raise ValueError(
                    "Document contains no searchable tokens: "
                    f"{chunk_id}"
                )

            validated_documents.append(document.copy())

        tokenized_documents = [
            self.tokenize(document["text"])
            for document in validated_documents
        ]

        bm25 = BM25Okapi(tokenized_documents)

        self.documents = validated_documents
        self.tokenized_documents = tokenized_documents
        self.bm25 = bm25

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[dict]:
        """Search all query variants and merge results using RRF."""

        if self.bm25 is None:
            raise RuntimeError(
                "Build the BM25 index using fit() first"
            )

        if (
            not isinstance(top_k, int)
            or isinstance(top_k, bool)
            or top_k <= 0
        ):
            raise ValueError(
                "top_k must be a positive integer"
            )

        query_variants = self.get_query_variants(query)

        if not query_variants:
            return []

        fused_scores = {}
        result_documents = {}

        for query_variant in query_variants:

            query_tokens = self.tokenize(query_variant)

            if not query_tokens:
                continue

            scores = self.bm25.get_scores(query_tokens)

            query_token_set = set(query_tokens)

            matching_indices = [
                index
                for index, document_tokens
                in enumerate(self.tokenized_documents)
                if query_token_set.intersection(document_tokens)
            ]

            ranked_indices = sorted(
                matching_indices,
                key=lambda index: (
                    -float(scores[index]),
                    self.documents[index]["chunk_id"],
                ),
            )

            for rank, index in enumerate(
                ranked_indices,
                start=1,
            ):
                document = self.documents[index]
                chunk_id = document["chunk_id"]

                # Standard Reciprocal Rank Fusion.
                contribution = 1.0 / (self.RRF_K + rank)

                fused_scores[chunk_id] = (
                    fused_scores.get(chunk_id, 0.0)
                    + contribution
                )

                result_documents[chunk_id] = document

        ranked_results = []

        for chunk_id, fused_score in fused_scores.items():

            result = result_documents[chunk_id].copy()
            result["score"] = fused_score

            ranked_results.append(result)

        ranked_results.sort(
            key=lambda result: (
                -result["score"],
                result["chunk_id"],
            )
        )

        return ranked_results[:top_k]
