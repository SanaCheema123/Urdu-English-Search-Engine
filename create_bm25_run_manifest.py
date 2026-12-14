import ast
import csv
import hashlib
import importlib.metadata
import inspect
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
METADATA_DIR = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "corpus"
    / "metadata"
)

INPUT_PATHS = (
    Path("backend/data/corpus/chunks/all_chunks.jsonl"),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_benchmark_repaired_20261206.csv"
    ),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_relevance_review_20261206.csv"
    ),
)

IMPLEMENTATION_PATHS = (
    Path("eval_bm25_20_query_retrieval.py"),
    Path("eval_bm25_20_query_metrics.py"),
    Path("backend/app/retrieval/bm25_search.py"),
    Path("backend/app/document_processing/roman_urdu_normalizer.py"),
    Path("backend/requirements.txt"),
)

OUTPUT_PATHS = (
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_retrieval_results_20261206.csv"
    ),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_retrieval_summary_20261206.csv"
    ),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_metrics_per_query_20261206.csv"
    ),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_metrics_summary_20261206.csv"
    ),
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_metrics_by_category_20261206.csv"
    ),
)

OPTIONAL_AUDIT_PATHS = (
    Path(
        "backend/data/corpus/metadata/"
        "bm25_20_query_independent_audit_20261207_094108.txt"
    ),
)

EXPECTED_COUNTS = {
    "corpus_records": 805,
    "query_count": 20,
    "relevance_review_rows": 110,
    "retrieval_result_rows": 185,
    "retrieval_summary_rows": 40,
    "per_query_metric_rows": 40,
    "overall_metric_rows": 2,
    "category_metric_rows": 8,
}


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read_csv_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise RuntimeError(f"CSV has no header: {path}")
        return list(reader), list(reader.fieldnames)


def count_jsonl_records(path):
    count = 0
    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as error:
                raise RuntimeError(
                    f"Invalid JSON on line {line_number} of {path}: {error}"
                ) from error
            count += 1
    return count


def sorted_distribution(values, numeric=False):
    counts = Counter(values)
    keys = sorted(counts, key=(lambda value: int(value)) if numeric else None)
    return {str(key): counts[key] for key in keys}


def file_record(relative_path, role, counts=None):
    path = PROJECT_ROOT / relative_path
    record = {
        "relative_path": relative_path.as_posix(),
        "file_size_bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "role": role,
    }
    if counts is not None:
        record["counts"] = counts
    return record


def is_findall_lower_call(call):
    if not isinstance(call, ast.Call):
        return False
    if not (
        isinstance(call.func, ast.Attribute)
        and call.func.attr == "findall"
        and isinstance(call.func.value, ast.Name)
        and call.func.value.id == "re"
    ):
        return False
    if len(call.args) < 2 or not isinstance(call.args[1], ast.Call):
        return False
    lower_call = call.args[1]
    return (
        isinstance(lower_call.func, ast.Attribute)
        and lower_call.func.attr == "lower"
        and isinstance(lower_call.func.value, ast.Name)
        and lower_call.func.value.id == "text"
    )


def extract_tokenizer(source, function_name, class_name=None):
    tree = ast.parse(source)
    parents = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if node.name != function_name:
            continue
        if class_name is None:
            parent = parents.get(node)
            if isinstance(parent, ast.ClassDef):
                continue
        else:
            parent = parents.get(node)
            if not isinstance(parent, ast.ClassDef) or parent.name != class_name:
                continue

        for call in ast.walk(node):
            if (
                is_findall_lower_call(call)
                and call.args
                and isinstance(call.args[0], ast.Constant)
                and isinstance(call.args[0].value, str)
            ):
                return {
                    "regex": call.args[0].value,
                    "lowercases_input": True,
                }
    return None


def bm25_constructor_calls(source):
    tree = ast.parse(source)
    calls = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "BM25Okapi"
        ):
            calls.append(
                {
                    "positional_argument_count": len(node.args),
                    "keyword_arguments": [item.arg for item in node.keywords],
                }
            )
    return calls


def check(value, verified, evidence):
    return {
        "value": value if verified else "unknown",
        "verification": "verified_from_current_source" if verified else "unknown",
        "evidence": evidence,
    }


def collect_methodology(source_texts):
    retrieval = source_texts["eval_bm25_20_query_retrieval.py"]
    search = source_texts["backend/app/retrieval/bm25_search.py"]
    normalizer = source_texts[
        "backend/app/document_processing/roman_urdu_normalizer.py"
    ]

    evaluator_tokenizer = extract_tokenizer(retrieval, "tokenize")
    search_tokenizer = extract_tokenizer(search, "tokenize", "BM25Search")
    tokenizer_equal = (
        evaluator_tokenizer is not None
        and evaluator_tokenizer == search_tokenizer
    )

    constructor_calls = (
        bm25_constructor_calls(retrieval)
        + bm25_constructor_calls(search)
    )
    explicit_parameters = (
        all(
            call["positional_argument_count"] == 1
            and not call["keyword_arguments"]
            for call in constructor_calls
        )
        if constructor_calls
        else False
    )

    variants_verified = all(
        phrase in search
        for phrase in (
            "variants = [query]",
            "BM25Search.is_roman_urdu_query(query)",
            "normalize_roman_urdu(query)",
            "normalize_roman_urdu_to_urdu_v2(query)",
            "variants.extend([",
        )
    )
    merge_verified = all(
        phrase in search
        for phrase in (
            "best_results = {}",
            'chunk_id = document["chunk_id"]',
            "chunk_id not in best_results",
            'score > best_results[chunk_id]["score"]',
        )
    )
    tie_break_verified = (
        'key=lambda result: (\n                -result["score"],\n                result["chunk_id"]'
        in search
        and "key=lambda item: (-item[0], item[1])" in retrieval
    )

    bm25_import_verified = (
        "from rank_bm25 import BM25Okapi" in retrieval
        and "from rank_bm25 import BM25Okapi" in search
        and "original_bm25 = BM25Okapi(corpus_token_lists)" in retrieval
        and "bm25 = BM25Okapi(tokenized_documents)" in search
    )

    return {
        "tokenizer": {
            "configuration": (
                evaluator_tokenizer if tokenizer_equal else "unknown"
            ),
            "comparison": check(
                "Evaluator and BM25Search tokenizers match",
                tokenizer_equal,
                [
                    "eval_bm25_20_query_retrieval.py: tokenize",
                    "backend/app/retrieval/bm25_search.py: BM25Search.tokenize",
                ],
            ),
        },
        "scoring": {
            "implementation": check(
                "rank_bm25.BM25Okapi",
                bm25_import_verified,
                [
                    "Both evaluator and BM25Search import BM25Okapi",
                    "Both construct BM25Okapi from corpus token lists",
                ],
            ),
            "constructor_calls_current_source": constructor_calls,
            "parameters_explicitly_supplied": (
                []
                if explicit_parameters
                else "unknown"
            ),
            "constructor_parameters_are_defaulted_in_current_source": (
                explicit_parameters
            ),
            "historical_effective_parameters": "unknown",
        },
        "original_method": {
            "query_input": check(
                "Raw query tokens; no query expansion in this scoring call",
                "original_scores = original_bm25.get_scores(tokenize(query))"
                in retrieval,
                ["eval_bm25_20_query_retrieval.py: original_scores"],
            )
        },
        "expanded_method": {
            "query_input": check(
                "BM25Search.search(query, top_k=len(documents))",
                "expanded_matches = expanded_search.search(query, top_k=len(documents))"
                in retrieval,
                ["eval_bm25_20_query_retrieval.py: expanded_matches"],
            ),
            "roman_urdu_variants": check(
                "Original, English-normalized, and Urdu-script V2 variants "
                "when Roman Urdu is detected; exact duplicate variants removed",
                variants_verified
                and "if BM25Search.is_roman_urdu_query(query):" in search
                and "seen = set()" in search
                and "normalize_roman_urdu" in normalizer
                and "normalize_roman_urdu_to_urdu_v2" in normalizer,
                [
                    "backend/app/retrieval/bm25_search.py: get_query_variants",
                    "backend/app/document_processing/roman_urdu_normalizer.py",
                ],
            ),
            "candidate_deduplication_and_aggregation": check(
                "Deduplicate by chunk_id; retain maximum BM25 score across variants",
                merge_verified,
                ["backend/app/retrieval/bm25_search.py: search"],
            ),
        },
        "filters_and_ranking": {
            "positive_score_filter": check(
                "score > 0",
                "if score > 0" in retrieval
                and 'float(result["score"]) > 0' in retrieval,
                ["Original and Expanded filtering in the retrieval evaluator"],
            ),
            "final_top_k": check(
                5,
                "original_top5 = original_matches[:5]" in retrieval
                and ")[:5]" in retrieval,
                ["Original and Expanded final top-five selection"],
            ),
            "expanded_candidate_retrieval_cap": check(
                "len(documents) (corpus size)",
                "expanded_search.search(query, top_k=len(documents))"
                in retrieval,
                ["Expanded search call in the retrieval evaluator"],
            ),
            "tie_breaking": check(
                "Score descending, then chunk_id ascending",
                tie_break_verified,
                [
                    "Original evaluator sort key: (-score, chunk_id)",
                    "BM25Search sort key: (-score, chunk_id)",
                ],
            ),
        },
        "corpus_and_tokenizer_equivalence": check(
            "Same documents and identical tokenized corpus are asserted",
            "expanded_search.fit(documents)" in retrieval
            and "assert expanded_search.tokenized_documents == corpus_token_lists"
            in retrieval,
            [
                "eval_bm25_20_query_retrieval.py: shared documents and "
                "tokenized_documents assertion"
            ],
        ),
    }


def current_environment():
    environment = {
        "label": "CURRENT SNAPSHOT — not historical run environment",
        "python_version": sys.version,
        "python_executable": sys.executable,
    }
    try:
        environment["rank_bm25_version"] = importlib.metadata.version(
            "rank-bm25"
        )
    except importlib.metadata.PackageNotFoundError:
        environment["rank_bm25_version"] = None

    try:
        from rank_bm25 import BM25Okapi

        signature = inspect.signature(BM25Okapi)
        environment["BM25Okapi_constructor_signature_current"] = str(signature)
        environment["BM25Okapi_constructor_defaults_current"] = {
            name: parameter.default
            for name, parameter in signature.parameters.items()
            if parameter.default is not inspect.Parameter.empty
        }
    except (ImportError, TypeError, ValueError) as error:
        environment["BM25Okapi_constructor_signature_current"] = None
        environment["BM25Okapi_constructor_defaults_current"] = None
        environment["BM25Okapi_signature_inspection_error"] = str(error)

    return environment


def build_manifest(snapshot_time):
    required_paths = INPUT_PATHS + IMPLEMENTATION_PATHS + OUTPUT_PATHS
    missing = [
        path.as_posix()
        for path in required_paths
        if not (PROJECT_ROOT / path).is_file()
    ]
    if missing:
        raise FileNotFoundError(
            "Required experiment files are missing; no manifest was created: "
            + ", ".join(missing)
        )

    corpus_count = count_jsonl_records(PROJECT_ROOT / INPUT_PATHS[0])
    query_rows, _ = read_csv_rows(PROJECT_ROOT / INPUT_PATHS[1])
    review_rows, _ = read_csv_rows(PROJECT_ROOT / INPUT_PATHS[2])
    retrieval_rows, _ = read_csv_rows(PROJECT_ROOT / OUTPUT_PATHS[0])
    retrieval_summary_rows, _ = read_csv_rows(
        PROJECT_ROOT / OUTPUT_PATHS[1]
    )
    per_query_rows, _ = read_csv_rows(PROJECT_ROOT / OUTPUT_PATHS[2])
    overall_rows, _ = read_csv_rows(PROJECT_ROOT / OUTPUT_PATHS[3])
    category_rows, _ = read_csv_rows(PROJECT_ROOT / OUTPUT_PATHS[4])

    reviewed_rows = [
        row
        for row in review_rows
        if row.get("review_status", "").strip() == "REVIEWED"
    ]

    input_counts = {
        "corpus_records": corpus_count,
        "query_count": len(query_rows),
        "relevance_review_rows": len(review_rows),
        "retrieval_result_rows": len(retrieval_rows),
        "retrieval_summary_rows": len(retrieval_summary_rows),
        "per_query_metric_rows": len(per_query_rows),
        "overall_metric_rows": len(overall_rows),
        "category_metric_rows": len(category_rows),
    }
    expected_count_checks = {
        name: input_counts[name] == expected
        for name, expected in EXPECTED_COUNTS.items()
    }
    reviewed_check = len(reviewed_rows) == 110 and len(review_rows) == 110

    source_texts = {}
    for relative_path in IMPLEMENTATION_PATHS:
        if relative_path.suffix == ".py":
            source_texts[relative_path.as_posix()] = (
                (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
            )

    file_records = {
        "inputs": [
            file_record(
                INPUT_PATHS[0],
                "input",
                {"nonblank_jsonl_record_count": corpus_count},
            ),
            file_record(
                INPUT_PATHS[1],
                "input",
                {
                    "query_count": len(query_rows),
                    "category_distribution": sorted_distribution(
                        row.get("category", "") for row in query_rows
                    ),
                },
            ),
            file_record(
                INPUT_PATHS[2],
                "input",
                {
                    "total_rows": len(review_rows),
                    "reviewed_rows": len(reviewed_rows),
                    "review_status_distribution": sorted_distribution(
                        row.get("review_status", "") for row in review_rows
                    ),
                    "grade_distribution": sorted_distribution(
                        [
                            row.get("relevance_grade", "")
                            for row in review_rows
                        ],
                        numeric=True,
                    ),
                },
            ),
        ],
        "implementation": [
            file_record(path, "implementation")
            for path in IMPLEMENTATION_PATHS
        ],
        "outputs": [
            file_record(
                OUTPUT_PATHS[0],
                "output",
                {
                    "row_count": len(retrieval_rows),
                    "method_distribution": sorted_distribution(
                        row.get("method", "") for row in retrieval_rows
                    ),
                },
            ),
            file_record(
                OUTPUT_PATHS[1],
                "output",
                {"row_count": len(retrieval_summary_rows)},
            ),
            file_record(
                OUTPUT_PATHS[2],
                "output",
                {"row_count": len(per_query_rows)},
            ),
            file_record(
                OUTPUT_PATHS[3],
                "output",
                {"row_count": len(overall_rows)},
            ),
            file_record(
                OUTPUT_PATHS[4],
                "output",
                {"row_count": len(category_rows)},
            ),
        ],
        "audit_reports": [
            file_record(path, "audit")
            for path in OPTIONAL_AUDIT_PATHS
            if (PROJECT_ROOT / path).is_file()
        ],
    }

    captured_hashes = {
        record["relative_path"]: record["sha256"]
        for records in file_records.values()
        for record in records
    }
    current_hashes_match = all(
        sha256_file(PROJECT_ROOT / relative_path) == digest
        for relative_path, digest in captured_hashes.items()
    )
    if not current_hashes_match:
        raise RuntimeError(
            "An experiment file changed while the snapshot was being captured; "
            "no manifest was created."
        )

    return {
        "manifest_type": "retrospective_snapshot",
        "historical_run_provenance_verified": False,
        "snapshot_created_at_utc": (
            snapshot_time.isoformat(timespec="seconds").replace("+00:00", "Z")
        ),
        "experiment_name": "20-query BM25 Original vs Expanded Retrieval",
        "experiment_artifact_date": "2026-12-06",
        **file_records,
        "environment": current_environment(),
        "retrieval_methodology": collect_methodology(source_texts),
        "known_limitations": [
            "Current hashes do not prove historical file contents.",
            "Current Python and package versions do not prove historical versions.",
            "The original execution timestamp is not established by artifact filenames.",
            "Reviewer identity, blinding, and adjudication history may be unavailable.",
            "Judged-pool recall is not exhaustive corpus recall.",
            "The requirements file does not pin rank-bm25; historical BM25 defaults "
            "cannot be established from the current environment.",
        ],
        "validation": {
            "required_files_present": True,
            "expected_data_counts": EXPECTED_COUNTS,
            "data_counts_match_expected": expected_count_checks,
            "all_110_relevance_rows_marked_reviewed": reviewed_check,
            "recorded_file_hashes_match_at_capture": True,
            "recorded_file_hashes_rechecked_after_write": True,
            "generated_json_read_back_and_validated": True,
            "manifest_file_excluded_from_input_hashes": True,
        },
        "_captured_hashes": captured_hashes,
    }


def unique_manifest_path(snapshot_time):
    stamp = snapshot_time.strftime("%Y%m%d_%H%M%S")
    base_name = f"bm25_20_query_retrospective_manifest_{stamp}"
    suffix = 0
    while True:
        extra = "" if suffix == 0 else f"_{suffix:03d}"
        candidate = METADATA_DIR / f"{base_name}{extra}.json"
        if not candidate.exists():
            return candidate
        suffix += 1


def main():
    snapshot_time = datetime.now(timezone.utc)
    manifest = build_manifest(snapshot_time)
    captured_hashes = manifest.pop("_captured_hashes")

    count_checks = manifest["validation"]["data_counts_match_expected"]
    if not all(count_checks.values()):
        raise RuntimeError(
            "Observed data counts do not match expected benchmark counts; "
            "no manifest was created."
        )
    if not manifest["validation"]["all_110_relevance_rows_marked_reviewed"]:
        raise RuntimeError(
            "The relevance review is not exactly 110 REVIEWED rows; "
            "no manifest was created."
        )

    METADATA_DIR.mkdir(parents=True, exist_ok=True)
    output_path = unique_manifest_path(snapshot_time)
    manifest["manifest_path"] = output_path.relative_to(PROJECT_ROOT).as_posix()

    created_by_this_run = False
    try:
        with output_path.open("x", encoding="utf-8", newline="\n") as file:
            created_by_this_run = True
            json.dump(manifest, file, ensure_ascii=False, indent=2)
            file.write("\n")

        with output_path.open("r", encoding="utf-8") as file:
            read_back = json.load(file)
        if (
            read_back.get("manifest_type") != "retrospective_snapshot"
            or read_back.get("historical_run_provenance_verified") is not False
            or read_back.get("manifest_path")
            != output_path.relative_to(PROJECT_ROOT).as_posix()
        ):
            raise RuntimeError("Manifest read-back validation failed.")

        mismatched = [
            relative_path
            for relative_path, digest in captured_hashes.items()
            if sha256_file(PROJECT_ROOT / relative_path) != digest
        ]
        if mismatched:
            raise RuntimeError(
                "Experiment files changed after capture: "
                + ", ".join(mismatched)
            )
    except Exception:
        if created_by_this_run and output_path.exists():
            output_path.unlink()
        raise

    print("Retrospective BM25 manifest created and validated.")
    print(f"Manifest: {output_path}")
    print(f"Snapshot UTC: {manifest['snapshot_created_at_utc']}")
    print(f"Required files hashed: {len(captured_hashes)}")
    print("Existing experiment files unchanged during capture: PASS")
    print("JSON read-back validation: PASS")
    print("Historical run provenance verified: NO")


if __name__ == "__main__":
    main()
