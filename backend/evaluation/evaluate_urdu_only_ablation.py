"""Evaluate Urdu-only BM25 against current RRF and validate Phase 2 RRF.

Historical compatibility is implemented only here. Production normalizers and
retrieval code are imported and left unchanged.
"""

import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from statistics import mean

from backend.app.document_processing import roman_urdu_normalizer as normalizer
from backend.app.retrieval.bm25_search import BM25Search
from backend.app.retrieval.corpus_loader import load_corpus_chunks


ROOT = Path(__file__).resolve().parents[2]
META = ROOT / "backend" / "data" / "corpus" / "metadata"
QUERIES_FILE = META / "bm25_20_query_benchmark_repaired_20261206.csv"
JUDGMENTS_FILE = META / "bm25_20_query_relevance_review_phase2_20261208.csv"
PHASE2_RESULTS = META / "rrf_bm25_20_query_results_phase2_20261208.csv"
PHASE2_METRICS = META / "rrf_bm25_20_query_metrics_phase2_20261208.csv"
TOP_K = 5
RRF_K = 60
HISTORICAL_ADDITIONS = frozenset({"internet", "hayatiyat", "parhaya", "jata"})
CURRENT_RRF = "Current production RRF-BM25"
URDU_ONLY = "Urdu-only BM25"
METRICS = (
    "judged_coverage_at_5",
    "precision_at_5_lower_bound",
    "judged_pool_recall_at_5",
    "mrr_at_5",
    "ndcg_at_5_lower_bound",
    "language_compliance_at_5",
)
NUMERIC_TOLERANCE = 1e-12


def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(f"Required input not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"Refusing to write an empty output: {path}")
    fields = list(dict.fromkeys(key for row in rows for key in row))
    # Exclusive creation guarantees an existing run is never overwritten.
    with path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def make_output_paths():
    base = datetime.now().strftime("%Y%m%d_%H%M%S") + "_urdu_only_v2"
    while True:
        paths = {
            "results": META / f"urdu_only_ablation_results_{base}.csv",
            "metrics": META / f"urdu_only_ablation_per_query_metrics_{base}.csv",
            "summary": META / f"urdu_only_ablation_summary_{base}.csv",
            "category": META / f"urdu_only_ablation_category_summary_{base}.csv",
            "historical": META / f"urdu_only_ablation_phase2_validation_{base}.csv",
        }
        if not any(path.exists() for path in paths.values()):
            return paths
        base += "_r"


def raw_bm25_ranking(engine, query):
    """Same token, match, score, and tie rules used per variant in search()."""
    tokens = engine.tokenize(query)
    if not tokens:
        return []
    scores = engine.bm25.get_scores(tokens)
    token_set = set(tokens)
    indices = [
        i for i, doc_tokens in enumerate(engine.tokenized_documents)
        if token_set.intersection(doc_tokens)
    ]
    indices.sort(key=lambda i: (-float(scores[i]), engine.documents[i]["chunk_id"]))
    ranked = []
    for i in indices:
        doc = engine.documents[i].copy()
        doc["score"] = float(scores[i])
        ranked.append(doc)
    return ranked


def historical_query_variants(query):
    """Recreate Phase 2 variants with the four later Urdu mappings absent."""
    if not isinstance(query, str) or not query.strip():
        return []
    words = normalizer._tokenize_roman_urdu(query)
    historical_urdu_map = {
        key: value for key, value in normalizer.ROMAN_URDU_TO_URDU.items()
        if key not in HISTORICAL_ADDITIONS
    }
    known = set(normalizer.ROMAN_URDU_DICTIONARY) | set(historical_urdu_map)
    roman = any(
        word in known and word not in BM25Search.ENGLISH_TERMS
        for word in words
    )
    variants = [query]
    if roman:
        english = normalizer._normalize_tokens_with_phrases(
            words,
            normalizer.ROMAN_URDU_DICTIONARY,
            normalizer.ROMAN_URDU_PHRASES,
        )
        urdu = normalizer._normalize_tokens_with_phrases(
            words,
            historical_urdu_map,
            normalizer.ROMAN_URDU_TO_URDU_PHRASES,
        )
        english_variant = " ".join(english)
        urdu_variant = " ".join(urdu)
        variants.extend((english_variant, urdu_variant))
        translated = [
            BM25Search.ENGLISH_TO_URDU_TERMS.get(token, token)
            for token in BM25Search.tokenize(urdu_variant)
        ]
        translated_variant = " ".join(translated)
        if translated_variant != urdu_variant:
            variants.append(translated_variant)
    unique = []
    seen = set()
    for variant in variants:
        variant = variant.strip()
        if variant and variant not in seen:
            seen.add(variant)
            unique.append(variant)
    return unique


def rrf_from_variants(engine, variants, top_k=TOP_K):
    """Evaluation-local copy of production's per-variant RRF aggregation."""
    fused_scores = {}
    documents = {}
    for variant in variants:
        for rank, document in enumerate(raw_bm25_ranking(engine, variant), 1):
            chunk_id = document["chunk_id"]
            fused_scores[chunk_id] = fused_scores.get(chunk_id, 0.0) + 1.0 / (RRF_K + rank)
            documents[chunk_id] = document
    results = []
    for chunk_id, score in fused_scores.items():
        result = documents[chunk_id].copy()
        result["score"] = score
        results.append(result)
    results.sort(key=lambda row: (-row["score"], row["chunk_id"]))
    return results[:top_k]


def calculate_metrics(results, judgments, expected_language):
    judged = relevant = language_matches = first_relevant = 0
    gains = []
    for rank in range(TOP_K):
        doc = results[rank] if rank < len(results) else None
        grade = judgments.get(doc["chunk_id"]) if doc else None
        if grade is None:
            gains.append(0)
        else:
            judged += 1
            relevant += grade >= 1
            if grade >= 1 and first_relevant == 0:
                first_relevant = rank + 1
            gains.append(2 ** grade - 1)
        if doc and doc.get("language") == expected_language:
            language_matches += 1
    total_relevant = sum(grade >= 1 for grade in judgments.values())
    ideal = sorted(judgments.values(), reverse=True)[:TOP_K]
    dcg = sum(gain / math.log2(rank + 2) for rank, gain in enumerate(gains))
    idcg = sum((2 ** grade - 1) / math.log2(rank + 2) for rank, grade in enumerate(ideal))
    return {
        "judged_coverage_at_5": judged / TOP_K,
        "precision_at_5_lower_bound": relevant / TOP_K,
        "judged_pool_recall_at_5": relevant / total_relevant if total_relevant else 0.0,
        "mrr_at_5": 1 / first_relevant if first_relevant else 0.0,
        "ndcg_at_5_lower_bound": dcg / idcg if idcg else 0.0,
        "language_compliance_at_5": language_matches / TOP_K,
        "judged_at_5": judged,
        "unjudged_at_5": TOP_K - judged,
        "relevant_at_5": relevant,
        "total_judged_relevant": total_relevant,
    }


def validate_historical(queries, historical, phase2_results, historical_metrics, phase2_metrics):
    phase2_by_query = defaultdict(list)
    for row in phase2_results:
        phase2_by_query[row["query_id"]].append(row)
    phase2_metrics_by_query = {
        row["query_id"]: row for row in phase2_metrics
        if row.get("method") == "Current RRF-BM25"
    }
    audit = []
    mismatches = []
    for item in queries:
        qid = item["query_id"]
        expected = sorted(phase2_by_query[qid], key=lambda row: int(row["rank"]))[:TOP_K]
        actual = historical[qid]
        id_match = [row["chunk_id"] for row in actual] == [row["chunk_id"] for row in expected]
        score_match = len(actual) == len(expected) and all(
            math.isclose(float(a["score"]), float(e["score"]), rel_tol=0.0, abs_tol=NUMERIC_TOLERANCE)
            for a, e in zip(actual, expected)
        )
        actual_metric = historical_metrics[qid]
        expected_metric = phase2_metrics_by_query.get(qid)
        metric_names = (*METRICS, "judged_at_5", "unjudged_at_5", "relevant_at_5", "total_judged_relevant")
        metric_diffs = []
        if expected_metric is None:
            metric_diffs.append("missing Phase 2 RRF metric row")
        else:
            for name in metric_names:
                if not math.isclose(float(actual_metric[name]), float(expected_metric[name]), rel_tol=0.0, abs_tol=NUMERIC_TOLERANCE):
                    metric_diffs.append(name)
        if not id_match:
            mismatches.append(f"{qid}: top-five chunk IDs differ")
        if not score_match:
            mismatches.append(f"{qid}: top-five scores differ")
        if metric_diffs:
            mismatches.append(f"{qid}: metrics differ ({', '.join(metric_diffs)})")
        audit.append({
            "query_id": qid,
            "historical_variants": " || ".join(historical[qid + "_variants"]),
            "phase2_chunk_ids": " | ".join(row["chunk_id"] for row in expected),
            "historical_chunk_ids": " | ".join(row["chunk_id"] for row in actual),
            "phase2_scores": " | ".join(row["score"] for row in expected),
            "historical_scores": " | ".join(f"{row['score']:.17g}" for row in actual),
            "chunk_ids_match": id_match,
            "scores_match": score_match,
            "metrics_match": not metric_diffs,
            "metric_differences": "; ".join(metric_diffs),
        })
    return audit, mismatches


def summarize(metric_rows, methods, group_field=None):
    rows = []
    groups = [None] if group_field is None else list(dict.fromkeys(row[group_field] for row in metric_rows))
    for group in groups:
        for method in methods:
            subset = [row for row in metric_rows if row["method"] == method and (group is None or row[group_field] == group)]
            record = {"method": method, "query_count": len(subset)}
            if group is not None:
                record[group_field] = group
            record.update({"mean_" + name: mean(float(row[name]) for row in subset) for name in METRICS})
            rows.append(record)
    return rows


def main():
    queries = read_csv(QUERIES_FILE)
    review_rows = read_csv(JUDGMENTS_FILE)
    phase2_results = read_csv(PHASE2_RESULTS)
    phase2_metrics = read_csv(PHASE2_METRICS)
    if len(queries) != 20 or len({row["query_id"] for row in queries}) != 20:
        raise ValueError(f"Expected 20 unique benchmark queries; found {len(queries)} rows")

    judgments = defaultdict(dict)
    for row in review_rows:
        if row.get("review_status") != "REVIEWED":
            raise ValueError(f"Unreviewed judgment: {row.get('query_id')} / {row.get('chunk_id')}")
        grade = int(row["relevance_grade"])
        if grade not in (0, 1, 2):
            raise ValueError(f"Invalid relevance grade: {grade}")
        qid, cid = row["query_id"], row["chunk_id"]
        if cid in judgments[qid]:
            raise ValueError(f"Duplicate judgment: {qid}, {cid}")
        judgments[qid][cid] = grade
    if sum(map(len, judgments.values())) != 126:
        raise ValueError(f"Expected 126 reviewed judgments; found {sum(map(len, judgments.values()))}")

    corpus = load_corpus_chunks()
    if len(corpus) != 805:
        raise ValueError(f"Expected canonical 805-chunk corpus; found {len(corpus)}")
    engine = BM25Search()
    engine.fit(corpus)

    current_by_query, historical_by_query = {}, {}
    variants_by_query = {}
    metric_rows, result_rows = [], []
    historical_metrics = {}
    for item in queries:
        qid, query = item["query_id"], item["query"]
        if qid not in judgments:
            raise ValueError(f"No human judgments found for {qid}")
        historical_variants = historical_query_variants(query)
        variants_by_query[qid] = historical_variants
        # Current production baseline is the direct production call, unchanged.
        current = engine.search(query, top_k=TOP_K)
        repeat = engine.search(query, top_k=TOP_K)
        current_repeatable = (
            [row["chunk_id"] for row in current] == [row["chunk_id"] for row in repeat]
            and all(math.isclose(float(a["score"]), float(b["score"]), rel_tol=0.0, abs_tol=NUMERIC_TOLERANCE) for a, b in zip(current, repeat))
        )
        if not current_repeatable:
            raise ValueError(f"Current production RRF is not reproducible for {qid}")
        historical = rrf_from_variants(engine, historical_variants)
        historical_by_query[qid] = historical
        historical_by_query[qid + "_variants"] = historical_variants
        current_by_query[qid] = current

        if BM25Search.is_roman_urdu_query(query):
            urdu_query = normalizer.normalize_roman_urdu_to_urdu_v2(query)
        else:
            urdu_query = query
        urdu_only = raw_bm25_ranking(engine, urdu_query)[:TOP_K]

        for method, results in ((CURRENT_RRF, current), (URDU_ONLY, urdu_only)):
            metrics = calculate_metrics(results, judgments[qid], item["expected_target_language"])
            metric_rows.append({"query_id": qid, "category": item["category"], "method": method, **metrics})
            for rank, result in enumerate(results, 1):
                grade = judgments[qid].get(result["chunk_id"])
                result_rows.append({
                    "query_id": qid, "category": item["category"], "method": method,
                    "query": query, "retrieval_query": query if method == CURRENT_RRF else urdu_query,
                    "rank": rank, "chunk_id": result["chunk_id"],
                    "document_name": result.get("document_title", result.get("document_name", "")),
                    "document_language": result.get("language", ""), "score": result.get("score", 0),
                    "relevance_grade": grade if grade is not None else "",
                    "judgment_status": "JUDGED" if grade is not None else "UNJUDGED",
                })
        historical_metrics[qid] = calculate_metrics(historical, judgments[qid], item["expected_target_language"])

    historical_audit, historical_mismatches = validate_historical(
        queries, historical_by_query, phase2_results, historical_metrics, phase2_metrics
    )
    outputs = make_output_paths()
    summary_rows = summarize(metric_rows, (CURRENT_RRF, URDU_ONLY))
    category_rows = summarize(metric_rows, (CURRENT_RRF, URDU_ONLY), "category")
    write_csv(outputs["results"], result_rows)
    write_csv(outputs["metrics"], metric_rows)
    write_csv(outputs["summary"], summary_rows)
    write_csv(outputs["category"], category_rows)
    write_csv(outputs["historical"], historical_audit)

    print(f"Corpus: {len(corpus)} chunks | Queries: {len(queries)} | Judgments: {sum(map(len, judgments.values()))}")
    print("Historical Phase 2 RRF validation:", "PASS (20/20: IDs, scores, metrics)" if not historical_mismatches else f"FAIL ({len(historical_mismatches)} discrepancies)")
    for mismatch in historical_mismatches:
        print("  " + mismatch)

    print('\nEnglish-query detection diagnostic:')
    for probe in ("internet", "internet kya hai aur kaise kaam karta hai"):
        print(f"  {probe!r}: Roman Urdu detected={BM25Search.is_roman_urdu_query(probe)}; variants={engine.get_query_variants(probe)}")
    print("  Smallest safe production fix to consider: add 'internet' to BM25Search.ENGLISH_TERMS, so it is excluded as a Roman Urdu detection token while R02 remains detected through its Roman Urdu words. No production change was made.")

    comparison_reproducible = all(len(current_by_query[item["query_id"]]) <= TOP_K for item in queries)
    print("Current production RRF reproducibility:", "PASS (called BM25Search.search twice per query; exact IDs/scores matched)" if comparison_reproducible else "FAIL")
    print("\nCurrent production RRF vs Urdu-only macro averages:")
    for metric in METRICS:
        vals = [(row["method"], float(row["mean_" + metric])) for row in summary_rows]
        if historical_mismatches or not comparison_reproducible:
            winner = "not declared: validation/reproducibility gate failed"
        else:
            best = max(value for _, value in vals)
            winners = [method for method, value in vals if math.isclose(value, best, rel_tol=0.0, abs_tol=NUMERIC_TOLERANCE)]
            winner = ", ".join(winners)
        print(f"{metric}: " + " | ".join(f"{method}={value:.4f}" for method, value in vals) + f" | winner: {winner}")
    print("\nOutputs (new exclusive filenames):")
    for key, path in outputs.items():
        print(f"{key}: {path}")


if __name__ == "__main__":
    main()
