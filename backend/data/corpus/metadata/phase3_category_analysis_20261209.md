# Phase 3 Four-Method Ablation Analysis

## Scope and data checks

The four CSV schemas were inspected before analysis:

| File | Rows | Relevant schema |
|---|---:|---|
| `ablation_results_phase3_20261209.csv` | 400 | `query_id`, `category`, `method`, `rank`, `chunk_id`, `score`, `relevance_grade`, `judgment_status` (plus query and document fields) |
| `ablation_metrics_phase3_20261209.csv` | 80 | One row per query and method; includes the six metrics analyzed below and judged/relevant counts |
| `ablation_summary_phase3_20261209.csv` | 4 | One overall macro-average row per Phase 3 method |
| `ablation_comparison_phase3_20261209.csv` | 7 | Historical Phase 2 and Phase 3 summary rows; its union schema includes fields that are blank for some row types |

The metrics file contains 20 query IDs, four methods per query, and five queries in each of Roman Urdu, Urdu, English, and Cross-lingual categories. The results file has 100 result rows per method. The comparison file is useful for context, but Phase 2 rows were calculated against the earlier judgment pool; because Phase 3 uses updated judgments, those historical metric values are not a strictly like-for-like comparison.

All values below are means over the five queries in each category, taken from the per-query metrics file. `P@5` is the reported precision lower bound; unjudged results count as zero. `Recall@5` is judged-pool recall. Language compliance follows the benchmark's `expected_target_language` field.

## Category comparison

### Roman Urdu (R01-R05, 5 queries)

| Method | P@5 | Judged-pool Recall@5 | MRR@5 | nDCG@5 | Language compliance | Judged coverage |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.600 | 0.413 | 0.667 | 0.468 | 0.480 | **0.960** |
| B_Urdu_Only | **0.840** | **0.663** | **1.000** | **0.759** | **1.000** | 0.920 |
| C_Original_Urdu_RRF | **0.840** | 0.661 | **1.000** | 0.739 | 0.920 | 0.840 |
| D_Weighted_RRF | 0.800 | 0.643 | **1.000** | 0.731 | **1.000** | 0.840 |

**Category leader:** B_Urdu_Only on the relevance measures, tied with C on precision and with C/D on MRR; tied with D on language compliance. A retrieves from the judged pool a little more often, but has substantially lower relevance, ranking quality, and target-language compliance. B's trade-off is 0.04 lower judged coverage than A.

### Urdu (U01-U05, 5 queries)

| Method | P@5 | Judged-pool Recall@5 | MRR@5 | nDCG@5 | Language compliance | Judged coverage |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.600 | 1.000 | 1.000 | 0.778 | 1.000 | 1.000 |
| B_Urdu_Only | 0.600 | 1.000 | 1.000 | 0.778 | 1.000 | 1.000 |
| C_Original_Urdu_RRF | 0.600 | 1.000 | 1.000 | 0.778 | 1.000 | 1.000 |
| D_Weighted_RRF | 0.600 | 1.000 | 1.000 | 0.778 | 1.000 | 1.000 |

**Category leader:** tie across all four methods on all six reported metrics. Retrieval output is effectively equivalent under these per-query metrics for this category.

### English (E01-E05, 5 queries)

| Method | P@5 | Judged-pool Recall@5 | MRR@5 | nDCG@5 | Language compliance | Judged coverage |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.600 | 1.000 | 0.840 | 0.796 | 1.000 | 1.000 |
| B_Urdu_Only | 0.600 | 1.000 | 0.840 | 0.796 | 1.000 | 1.000 |
| C_Original_Urdu_RRF | 0.600 | 1.000 | 0.840 | 0.796 | 1.000 | 1.000 |
| D_Weighted_RRF | 0.600 | 1.000 | 0.840 | 0.796 | 1.000 | 1.000 |

**Category leader:** tie across all four methods on all six metrics. The Urdu-only method did not harm English queries in this tested set, but it also showed no measured advantage there.

### Cross-lingual (C01-C05, 5 queries)

| Method | P@5 | Judged-pool Recall@5 | MRR@5 | nDCG@5 | Language compliance | Judged coverage |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.800 | 1.000 | 0.900 | 0.891 | 0.000 | 1.000 |
| B_Urdu_Only | 0.800 | 1.000 | 0.900 | 0.891 | 0.000 | 1.000 |
| C_Original_Urdu_RRF | 0.800 | 1.000 | 0.900 | 0.891 | 0.000 | 1.000 |
| D_Weighted_RRF | 0.800 | 1.000 | 0.900 | 0.891 | 0.000 | 1.000 |

**Category leader:** tie across all four methods on all six metrics. The zero language-compliance score is shared by every method, not a difference between them. In the benchmark, C01-C03 are Urdu queries with English as the expected target and C04-C05 are English queries with Urdu as the expected target; the retrieved top-five language did not match that target in these runs. Relevance and target-language compliance therefore tell different stories here: judged-pool recall is 1.0, while target-language compliance is 0.0.

## Overall results across all 20 queries

| Method | P@5 | Judged-pool Recall@5 | MRR@5 | nDCG@5 | Language compliance | Judged coverage |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.650 | 0.853 | 0.852 | 0.734 | 0.620 | **0.990** |
| B_Urdu_Only | **0.710** | **0.916** | **0.935** | **0.806** | **0.750** | 0.980 |
| C_Original_Urdu_RRF | **0.710** | 0.915 | **0.935** | 0.801 | 0.730 | 0.960 |
| D_Weighted_RRF | 0.700 | 0.911 | **0.935** | 0.799 | **0.750** | 0.960 |

**Overall winner among the four Phase 3 methods: B_Urdu_Only.** It has the highest mean judged-pool recall and nDCG, and ties for the highest precision, MRR, and language compliance. Its lead over C is small for recall (0.0005) and nDCG (about 0.0049); the CSV values do not establish that this difference is statistically reliable. A_Current_RRF has the highest judged coverage, 0.99 versus B's 0.98, meaning it returns slightly more results with judgments attached; its relevance and language-compliance scores are lower.

## Query-level differences and regressions

Method differences occur in the Roman Urdu group. For each Urdu, English, and Cross-lingual query, all four methods have identical values for the six analyzed metrics in the supplied metrics file.

- **R01:** B improves over A: P@5 is 1.00 vs 0.80, nDCG is 0.903 vs 0.530, and language compliance is 1.00 vs 0.40. Both have MRR 1.00. This is a clear B win on quality and language, while coverage is 1.00 for B and A.
- **R02:** A is the important exception to B's Roman Urdu advantage. A has P@5 0.80, recall 0.36, and nDCG 0.73, versus B at 0.40, 0.18, and 0.47. All methods have MRR 1.00 here, so the first relevant result appears at rank one even though the remaining ranking quality differs. B has language compliance 1.00 versus A's 0.60. This query demonstrates a per-query regression hidden by B's category and overall averages.
- **R03:** A is notably worse than B/C/D: P@5 0.40 vs 1.00, MRR 0.50 vs 1.00, nDCG 0.215 vs 0.770, and language compliance 0.40 vs 1.00.
- **R04:** A again trails B/C/D: P@5 0.40 vs 0.80, MRR 0.50 vs 1.00, nDCG 0.360 vs 0.854, and compliance 0.40 vs 1.00.
- **R05:** A has P@5 0.60, MRR 0.333, and nDCG 0.510; B/C/D each have 1.00, 1.00, and 0.797 respectively. This is another large A regression.
- **E03** is the weakest English query for all methods: P@5 0.20, MRR 0.20, and nDCG 0.387. Since methods tie on it, it signals a shared retrieval difficulty rather than a method-specific regression.
- **C05** is the weakest Cross-lingual query for all methods on top-five placement: P@5 0.60, MRR 0.50, and nDCG 0.709, despite judged-pool recall of 1.00. The relevant judged pool is reached within five, but the graded ordering is weaker than on C01-C04.

## Does the aggregate hide category regressions-

Yes, in two ways. First, the overall B advantage is concentrated in Roman Urdu: B/C/D are tied across all six metrics for Urdu, English, and Cross-lingual. The aggregate winner should therefore not be interpreted as a universal per-category improvement. Second, Roman Urdu averages hide the R02 reversal, where A beats B on precision, judged-pool recall, and nDCG. Conversely, A's comparatively high Roman Urdu judged coverage does not compensate for its weaker quality on R03-R05.

No category-level regression for B versus A appears in the supplied aggregate metrics: B is better on the main quality metrics in Roman Urdu and tied in the other three categories, while losing slightly on Roman Urdu judged coverage. However, the R02 query-level regression is material and merits targeted review before a production switch.

## Production recommendation

- **Overall winner on this benchmark:** B_Urdu_Only, based on the strongest overall relevance ranking metrics and tied-best precision, MRR, and language compliance.
- **Category-specific recommendation:** B_Urdu_Only for Roman Urdu as a category; in Urdu, English, and Cross-lingual, the four methods are tied on the reported measures, so this experiment provides no category-based reason to replace the current method there.
- **Practical strategy:** consider a category-aware Urdu-only path for Roman Urdu, while retaining current behavior elsewhere, but validate the R02 exception and expand the benchmark before shipping. A wholesale production change is not justified by this small evaluation alone. Cross-lingual behavior especially needs a product decision: all four methods score zero on the benchmark's target-language compliance despite strong judged-pool relevance.

## Limitations

This is a 20-query benchmark with only five queries per category. Category averages can move substantially when one query changes, and the results do not establish statistical significance or broad generalization. Judged-pool recall is recall only over the judged candidate pool, not over the full 805-chunk corpus. Precision and nDCG are reported as lower bounds because unjudged retrieved chunks are treated as non-relevant/zero gain. Judged coverage is high (0.96-1.00 overall by method), but not exhaustive; in particular, R02 has an enlarged judged pool after the seven approvals. The historical Phase 2 comparison rows also use the earlier judgment set and should not be read as a controlled comparison against the Phase 3 methods.
