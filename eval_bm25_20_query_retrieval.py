import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from rank_bm25 import BM25Okapi

from backend.app.retrieval.bm25_search import BM25Search


PROJECT_ROOT = Path(__file__).resolve().parent
CORPUS_PATH = PROJECT_ROOT / "backend" / "data" / "corpus" / "chunks" / "all_chunks.jsonl"
BENCHMARK_PATH = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_20_query_benchmark_repaired_20261206.csv"
RESULTS_PATH = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_20_query_retrieval_results_20261206.csv"
SUMMARY_PATH = PROJECT_ROOT / "backend" / "data" / "corpus" / "metadata" / "bm25_20_query_retrieval_summary_20261206.csv"

EXPECTED_CORPUS_SIZE = 805
EXPECTED_QUERY_COUNT = 20
EXPECTED_METHODS = ("Original BM25", "Expanded BM25")


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def tokenize(text):
    return re.findall(
        r"[A-Za-z0-9_]+|[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]+",
        text.lower(),
    )


def load_jsonl(path):
    records = []
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise RuntimeError(
                    f"Invalid JSON on corpus line {line_number}: {error}"
                ) from error
    return records


def load_benchmark(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        required = {
            "query_id",
            "category",
            "query",
            "query_language",
            "expected_target_language",
            "review_status",
        }
        assert reader.fieldnames is not None
        missing = required - set(reader.fieldnames)
        assert not missing, f"Benchmark is missing columns: {sorted(missing)}"
        return list(reader)


def format_variants(variants):
    return " || ".join(variants)


def main():
    assert not RESULTS_PATH.exists(), f"Refusing to overwrite: {RESULTS_PATH}"
    assert not SUMMARY_PATH.exists(), f"Refusing to overwrite: {SUMMARY_PATH}"

    corpus_hash_before = file_sha256(CORPUS_PATH)
    benchmark_hash_before = file_sha256(BENCHMARK_PATH)

    raw_chunks = load_jsonl(CORPUS_PATH)
    assert len(raw_chunks) == EXPECTED_CORPUS_SIZE, (
        f"Expected exactly {EXPECTED_CORPUS_SIZE} corpus chunks, "
        f"found {len(raw_chunks)}"
    )

    documents = []
    chunk_ids = []
    for chunk in raw_chunks:
        required = {"chunk_id", "document_title", "language", "text"}
        missing = required - set(chunk)
        assert not missing, f"Corpus chunk is missing fields: {sorted(missing)}"
        documents.append(
            {
                "chunk_id": chunk["chunk_id"],
                "document_name": chunk["document_title"],
                "language": chunk["language"],
                "text": chunk["text"],
            }
        )
        chunk_ids.append(chunk["chunk_id"])

    assert len(set(chunk_ids)) == EXPECTED_CORPUS_SIZE

    benchmark_rows = load_benchmark(BENCHMARK_PATH)
    assert len(benchmark_rows) == EXPECTED_QUERY_COUNT
    query_ids = [row["query_id"] for row in benchmark_rows]
    assert len(set(query_ids)) == EXPECTED_QUERY_COUNT

    corpus_token_lists = [tokenize(document["text"]) for document in documents]
    original_bm25 = BM25Okapi(corpus_token_lists)

    expanded_search = BM25Search()
    expanded_search.fit(documents)
    assert expanded_search.tokenized_documents == corpus_token_lists

    result_rows = []
    summary_rows = []
    no_result_cases = []

    for benchmark in benchmark_rows:
        query_id = benchmark["query_id"]
        category = benchmark["category"]
        query = benchmark["query"]
        query_language = benchmark["query_language"]
        expected_target_language = benchmark["expected_target_language"]

        variants = expanded_search.get_query_variants(query)
        variants_text = format_variants(variants)

        original_scores = original_bm25.get_scores(tokenize(query))
        original_ranked = sorted(
            (
                (float(original_scores[index]), documents[index]["chunk_id"], index)
                for index in range(len(documents))
            ),
            key=lambda item: (-item[0], item[1]),
        )

        original_matches = [
            (score, chunk_id, index)
            for score, chunk_id, index in original_ranked
            if score > 0
        ]

        original_top5 = original_matches[:5]
        original_results = []
        for rank, (score, chunk_id, index) in enumerate(original_top5, start=1):
            document = documents[index]
            original_results.append(
                {
                    "query_id": query_id,
                    "category": category,
                    "query": query,
                    "query_language": query_language,
                    "expected_target_language": expected_target_language,
                    "method": "Original BM25",
                    "rank": rank,
                    "chunk_id": chunk_id,
                    "document_name": document["document_name"],
                    "document_language": document["language"],
                    "language_match": (
                        "yes"
                        if document["language"] == expected_target_language
                        else "no"
                    ),
                    "score": score,
                    "query_variants": variants_text,
                    "text": document["text"],
                }
            )

        expanded_matches = expanded_search.search(query, top_k=len(documents))
        expanded_matches = [
            result for result in expanded_matches if float(result["score"]) > 0
        ]
        expanded_matches = sorted(
            expanded_matches,
            key=lambda result: (-float(result["score"]), result["chunk_id"]),
        )[:5]

        expanded_results = []
        for rank, result in enumerate(expanded_matches, start=1):
            expanded_results.append(
                {
                    "query_id": query_id,
                    "category": category,
                    "query": query,
                    "query_language": query_language,
                    "expected_target_language": expected_target_language,
                    "method": "Expanded BM25",
                    "rank": rank,
                    "chunk_id": result["chunk_id"],
                    "document_name": result["document_name"],
                    "document_language": result["language"],
                    "language_match": (
                        "yes"
                        if result["language"] == expected_target_language
                        else "no"
                    ),
                    "score": float(result["score"]),
                    "query_variants": variants_text,
                    "text": result["text"],
                }
            )

        method_results = {
            "Original BM25": original_results,
            "Expanded BM25": expanded_results,
        }
        for method in EXPECTED_METHODS:
            method_rows = method_results[method]
            assert len(method_rows) <= 5
            assert [row["rank"] for row in method_rows] == list(
                range(1, len(method_rows) + 1)
            )
            assert len({row["chunk_id"] for row in method_rows}) == len(method_rows)

            summary_rows.append(
                {
                    "query_id": query_id,
                    "category": category,
                    "method": method,
                    "retrieved_count": len(method_rows),
                    "query_variants": variants_text,
                    "no_results": "yes" if not method_rows else "no",
                }
            )
            if not method_rows:
                no_result_cases.append((query_id, method))

            result_rows.extend(method_rows)

    assert len(summary_rows) == 40
    summary_counts = Counter(
        (row["query_id"], row["method"]) for row in summary_rows
    )
    assert set(summary_counts) == {
        (query_id, method)
        for query_id in query_ids
        for method in EXPECTED_METHODS
    }
    assert all(count == 1 for count in summary_counts.values())
    assert all(
        sum(row["method"] == method for row in summary_rows) == 20
        for method in EXPECTED_METHODS
    )

    unique_result_queries = {
        row["query_id"] for row in result_rows
    }

    result_fieldnames = [
        "query_id",
        "category",
        "query",
        "query_language",
        "expected_target_language",
        "method",
        "rank",
        "chunk_id",
        "document_name",
        "document_language",
        "language_match",
        "score",
        "query_variants",
        "text",
    ]
    summary_fieldnames = [
        "query_id",
        "category",
        "method",
        "retrieved_count",
        "query_variants",
        "no_results",
    ]

    with RESULTS_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=result_fieldnames)
        writer.writeheader()
        writer.writerows(result_rows)

    with SUMMARY_PATH.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=summary_fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)

    corpus_hash_after = file_sha256(CORPUS_PATH)
    benchmark_hash_after = file_sha256(BENCHMARK_PATH)
    assert corpus_hash_before == corpus_hash_after
    assert benchmark_hash_before == benchmark_hash_after

    per_method_counts = Counter(row["method"] for row in result_rows)

    print("BM25 20-query retrieval validation report")
    print("- Corpus size: 805")
    print("- Unique corpus chunk IDs: 805")
    print("- Benchmark query count: 20")
    print("- Summary rows: 40")
    print("- Result rows: {}".format(len(result_rows)))
    print("- Unique result queries: {}".format(len(unique_result_queries)))
    print("- Original BM25 result count: {}".format(per_method_counts["Original BM25"]))
    print("- Expanded BM25 result count: {}".format(per_method_counts["Expanded BM25"]))
    print("- Summary rows by method:")
    print("  - Original BM25: 20")
    print("  - Expanded BM25: 20")
    print("- No-result cases: {}".format(len(no_result_cases)))
    if no_result_cases:
        for query_id, method in no_result_cases:
            print("  - {} / {}".format(query_id, method))
    else:
        print("  - None")
    print("- Corpus unchanged: PASS")
    print("- Repaired benchmark unchanged: PASS")
    print("- Results CSV: {}".format(RESULTS_PATH))
    print("- Summary CSV: {}".format(SUMMARY_PATH))


if __name__ == "__main__":
    main()
