# Urdu-only Ablation: Roman Urdu Error Analysis

Read-only analysis of the three requested saved CSVs. The result CSV has no retrieved chunk text field, so content-level claims cannot be verified from these files; the analysis below uses saved titles, languages, grades, ranks, and per-query metrics. Grade 0 means judged irrelevant; blank grade means unjudged and is not treated as irrelevant.

Language match is shown against Urdu (`ur`), the target language for these Roman Urdu queries. `Yes` means document language is `ur`.

## Per-query top five

### R01: computer kaise kaam karta hai

| Method | Rank | Chunk ID | Document title | Document language | Language match | Relevance grade / judgment |
|---|---:|---|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_computer_chunk_31` | Computer | en | No | 1 / JUDGED |
| Current production RRF-BM25 | 2 | `en_wiki_computer_chunk_45` | Computer | en | No | 2 / JUDGED |
| Current production RRF-BM25 | 3 | `ur_wiki_computer_chunk_9` | کمپیوٹر | ur | Yes | 1 / JUDGED |
| Current production RRF-BM25 | 4 | `ur_wiki_computer_chunk_15` | کمپیوٹر | ur | Yes | 2 / JUDGED |
| Current production RRF-BM25 | 5 | `en_wiki_computer_chunk_21` | Computer | en | No | 0 / JUDGED |
| Urdu-only BM25 | 1 | `ur_wiki_computer_chunk_5` | کمپیوٹر | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 2 | `ur_wiki_computer_chunk_17` | کمپیوٹر | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 3 | `ur_wiki_computer_chunk_15` | کمپیوٹر | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 4 | `ur_wiki_computer_chunk_14` | کمپیوٹر | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 5 | `ur_wiki_computer_chunk_1` | کمپیوٹر | ur | Yes | 2 / JUDGED |

- Relevant Urdu-only results missed by RRF: `ur_wiki_computer_chunk_5` (grade 2, rank 1), `ur_wiki_computer_chunk_17` (grade 2, rank 2), `ur_wiki_computer_chunk_14` (grade 1, rank 4), `ur_wiki_computer_chunk_1` (grade 2, rank 5).
- Relevant RRF results missed by Urdu-only: `en_wiki_computer_chunk_31` (grade 1, rank 1), `en_wiki_computer_chunk_45` (grade 2, rank 2), `ur_wiki_computer_chunk_9` (grade 1, rank 3).
- Judged irrelevant (grade 0): RRF `en_wiki_computer_chunk_21` (grade 0, rank 5); Urdu-only None.
- Both methods fail at top 5 (zero judged relevant results): No.

Per-query metrics (saved values):

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 1.000 | 0.800 | 0.400 | 1.000 | 0.530 | 0.400 |
| Urdu-only BM25 | 1.000 | 1.000 | 0.500 | 1.000 | 0.903 | 1.000 |

### R02: internet kya hai aur kaise kaam karta hai

| Method | Rank | Chunk ID | Document title | Document language | Language match | Relevance grade / judgment |
|---|---:|---|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_internet_chunk_38` | Internet | en | No | 2 / JUDGED |
| Current production RRF-BM25 | 2 | `en_wiki_internet_chunk_31` | Internet | en | No | 1 / JUDGED |
| Current production RRF-BM25 | 3 | `ur_wiki_internet_chunk_11` | انٹرنیٹ | ur | Yes | 2 / JUDGED |
| Current production RRF-BM25 | 4 | `ur_wiki_internet_chunk_1` | انٹرنیٹ | ur | Yes | Unjudged |
| Current production RRF-BM25 | 5 | `ur_wiki_internet_chunk_10` | انٹرنیٹ | ur | Yes | Unjudged |
| Urdu-only BM25 | 1 | `ur_wiki_internet_chunk_11` | انٹرنیٹ | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 2 | `ur_wiki_computer_chunk_5` | کمپیوٹر | ur | Yes | 0 / JUDGED |
| Urdu-only BM25 | 3 | `ur_wiki_science_chunk_42` | سائنس | ur | Yes | 0 / JUDGED |
| Urdu-only BM25 | 4 | `ur_wiki_internet_chunk_10` | انٹرنیٹ | ur | Yes | Unjudged |
| Urdu-only BM25 | 5 | `ur_wiki_internet_chunk_1` | انٹرنیٹ | ur | Yes | Unjudged |

- Relevant Urdu-only results missed by RRF: None.
- Relevant RRF results missed by Urdu-only: `en_wiki_internet_chunk_38` (grade 2, rank 1), `en_wiki_internet_chunk_31` (grade 1, rank 2).
- Judged irrelevant (grade 0): RRF None; Urdu-only `ur_wiki_computer_chunk_5` (grade 0, rank 2), `ur_wiki_science_chunk_42` (grade 0, rank 3).
- Both methods fail at top 5 (zero judged relevant results): No.

Per-query metrics (saved values):

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 0.600 | 0.600 | 0.750 | 1.000 | 0.752 | 0.600 |
| Urdu-only BM25 | 0.600 | 0.200 | 0.250 | 1.000 | 0.440 | 1.000 |

### R03: zaraat kya hai aur iski ahmiyat kya hai

| Method | Rank | Chunk ID | Document title | Document language | Language match | Relevance grade / judgment |
|---|---:|---|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_education_chunk_25` | Education | en | No | 0 / JUDGED |
| Current production RRF-BM25 | 2 | `ur_wiki_agriculture_chunk_9` | زراعت | ur | Yes | 1 / JUDGED |
| Current production RRF-BM25 | 3 | `en_wiki_education_chunk_26` | Education | en | No | 0 / JUDGED |
| Current production RRF-BM25 | 4 | `ur_wiki_agriculture_chunk_4` | زراعت | ur | Yes | 1 / JUDGED |
| Current production RRF-BM25 | 5 | `en_wiki_education_chunk_42` | Education | en | No | 0 / JUDGED |
| Urdu-only BM25 | 1 | `ur_wiki_agriculture_chunk_9` | زراعت | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 2 | `ur_wiki_agriculture_chunk_4` | زراعت | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 3 | `ur_wiki_agriculture_chunk_8` | زراعت | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 4 | `ur_wiki_agriculture_chunk_1` | زراعت | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 5 | `ur_wiki_agriculture_chunk_17` | زراعت | ur | Yes | 1 / JUDGED |

- Relevant Urdu-only results missed by RRF: `ur_wiki_agriculture_chunk_8` (grade 1, rank 3), `ur_wiki_agriculture_chunk_1` (grade 2, rank 4), `ur_wiki_agriculture_chunk_17` (grade 1, rank 5).
- Relevant RRF results missed by Urdu-only: None.
- Judged irrelevant (grade 0): RRF `en_wiki_education_chunk_25` (grade 0, rank 1), `en_wiki_education_chunk_26` (grade 0, rank 3), `en_wiki_education_chunk_42` (grade 0, rank 5); Urdu-only None.
- Both methods fail at top 5 (zero judged relevant results): No.

Per-query metrics (saved values):

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 1.000 | 0.400 | 0.400 | 0.500 | 0.215 | 0.400 |
| Urdu-only BM25 | 1.000 | 1.000 | 1.000 | 1.000 | 0.770 | 1.000 |

### R04: hayatiyat mein kya parhaya jata hai

| Method | Rank | Chunk ID | Document title | Document language | Language match | Relevance grade / judgment |
|---|---:|---|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_history_chunk_3` | History | en | No | 0 / JUDGED |
| Current production RRF-BM25 | 2 | `ur_wiki_biology_chunk_4` | حیاتیات | ur | Yes | 2 / JUDGED |
| Current production RRF-BM25 | 3 | `en_wiki_education_chunk_42` | Education | en | No | 0 / JUDGED |
| Current production RRF-BM25 | 4 | `ur_wiki_biology_chunk_6` | حیاتیات | ur | Yes | 2 / JUDGED |
| Current production RRF-BM25 | 5 | `en_wiki_education_chunk_41` | Education | en | No | 0 / JUDGED |
| Urdu-only BM25 | 1 | `ur_wiki_biology_chunk_4` | حیاتیات | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 2 | `ur_wiki_biology_chunk_6` | حیاتیات | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 3 | `ur_wiki_biology_chunk_8` | حیاتیات | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 4 | `ur_wiki_biology_chunk_9` | حیاتیات | ur | Yes | Unjudged |
| Urdu-only BM25 | 5 | `ur_wiki_biology_chunk_5` | حیاتیات | ur | Yes | 2 / JUDGED |

- Relevant Urdu-only results missed by RRF: `ur_wiki_biology_chunk_8` (grade 2, rank 3), `ur_wiki_biology_chunk_5` (grade 2, rank 5).
- Relevant RRF results missed by Urdu-only: None.
- Judged irrelevant (grade 0): RRF `en_wiki_history_chunk_3` (grade 0, rank 1), `en_wiki_education_chunk_42` (grade 0, rank 3), `en_wiki_education_chunk_41` (grade 0, rank 5); Urdu-only None.
- Both methods fail at top 5 (zero judged relevant results): No.

Per-query metrics (saved values):

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 1.000 | 0.400 | 0.400 | 0.500 | 0.360 | 0.400 |
| Urdu-only BM25 | 0.800 | 0.800 | 0.800 | 1.000 | 0.854 | 1.000 |

### R05: tajdeed pazeer tawanai kya hoti hai

| Method | Rank | Chunk ID | Document title | Document language | Language match | Relevance grade / judgment |
|---|---:|---|---|---|---|---|
| Current production RRF-BM25 | 1 | `ur_wiki_energy_chunk_5` | توانائی | ur | Yes | 0 / JUDGED |
| Current production RRF-BM25 | 2 | `en_wiki_renewable_energy_chunk_58` | Renewable energy | en | No | 0 / JUDGED |
| Current production RRF-BM25 | 3 | `ur_wiki_renewable_energy_chunk_1` | قابل تجدید توانائی | ur | Yes | 2 / JUDGED |
| Current production RRF-BM25 | 4 | `en_wiki_renewable_energy_chunk_1` | Renewable energy | en | No | 2 / JUDGED |
| Current production RRF-BM25 | 5 | `ur_wiki_renewable_energy_chunk_2` | قابل تجدید توانائی | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 1 | `ur_wiki_renewable_energy_chunk_1` | قابل تجدید توانائی | ur | Yes | 2 / JUDGED |
| Urdu-only BM25 | 2 | `ur_wiki_renewable_energy_chunk_2` | قابل تجدید توانائی | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 3 | `ur_wiki_renewable_energy_chunk_3` | قابل تجدید توانائی | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 4 | `ur_wiki_renewable_energy_chunk_4` | قابل تجدید توانائی | ur | Yes | 1 / JUDGED |
| Urdu-only BM25 | 5 | `ur_wiki_renewable_energy_chunk_5` | قابل تجدید توانائی | ur | Yes | 1 / JUDGED |

- Relevant Urdu-only results missed by RRF: `ur_wiki_renewable_energy_chunk_3` (grade 1, rank 3), `ur_wiki_renewable_energy_chunk_4` (grade 1, rank 4), `ur_wiki_renewable_energy_chunk_5` (grade 1, rank 5).
- Relevant RRF results missed by Urdu-only: `en_wiki_renewable_energy_chunk_1` (grade 2, rank 4).
- Judged irrelevant (grade 0): RRF `ur_wiki_energy_chunk_5` (grade 0, rank 1), `en_wiki_renewable_energy_chunk_58` (grade 0, rank 2); Urdu-only None.
- Both methods fail at top 5 (zero judged relevant results): No.

Per-query metrics (saved values):

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 1.000 | 0.600 | 0.500 | 0.333 | 0.512 | 0.600 |
| Urdu-only BM25 | 1.000 | 1.000 | 0.833 | 1.000 | 0.797 | 1.000 |

## Error patterns

- **RRF mixes relevant and irrelevant language-specific material.** In R03, English Education chunks at ranks 1, 3, and 5 are all grade 0, while the Urdu-only top five are all judged relevant agriculture chunks. In R04, RRF alternates two relevant Urdu biology chunks with three grade-0 English History/Education chunks; Urdu-only returns four judged relevant Urdu Biology chunks and one unjudged chunk.
- **Urdu-only can be language-compliant but topically noisy.** For R02, its ranks 2 and 3 are grade-0 Urdu Computer and Science chunks; the two lower Urdu Internet results are unjudged. RRF returns two judged relevant English Internet results, one relevant Urdu Internet result, and two unjudged Urdu Internet results.
- **R01 exposes a relevant-document tradeoff.** Urdu-only returns five judged Urdu Computer chunks, all relevant. RRF includes relevant English and Urdu chunks but spends rank 5 on a grade-0 English Computer chunk. The result set overlap is only `ur_wiki_computer_chunk_15`.
- **R05 shows retrieval of both useful and misleading energy material.** RRF puts grade-0 Urdu Energy and English Renewable energy chunks at ranks 1 and 2, then returns three relevant renewable-energy chunks. Urdu-only puts five judged relevant Urdu renewable-energy chunks in its top five; it misses one relevant English chunk that RRF retrieves.
- **No Roman Urdu query is a complete top-five relevance failure for both methods** under the criterion of zero grade >= 1 judgments in both top fives. R02 is the weakest Urdu-only case: one relevant judged result, two grade-0 results, and two unjudged results.

Retrieved text is not embedded in the specified results CSV, so these observations describe the judged ranking behavior and document labels, not the full content or exact topical cause inside each chunk. Unjudged results are evidence gaps, not errors established by the review.

## Roman Urdu macro averages

| Method | Coverage@5 | Precision@5 | Judged-pool recall@5 | MRR@5 | nDCG@5 | Language compliance@5 |
|---|---:|---:|---:|---:|---:|---:|
| Current production RRF-BM25 | 0.9200 | 0.5600 | 0.4900 | 0.6667 | 0.4736 | 0.4800 |
| Urdu-only BM25 | 0.8800 | 0.8000 | 0.6767 | 1.0000 | 0.7526 | 1.0000 |

The requested overall summary covers all 20 benchmark queries; it is not Roman Urdu-only. For context, its saved means are: Current production RRF-BM25: coverage 0.9700, precision 0.6400, recall 0.8725, MRR 0.8517, nDCG 0.7367, language compliance 0.6200; Urdu-only BM25: coverage 0.9200, precision 0.6700, recall 0.8692, MRR 0.8850, nDCG 0.7589, language compliance 0.7400.

## Conclusion

Across these five Roman Urdu queries, Urdu-only has higher precision, judged-pool recall, MRR, nDCG, and Urdu language compliance, while RRF has slightly higher judged coverage because it retrieves some English judged material and returns fewer unjudged results overall. The query-level evidence is mixed: Urdu-only improves R01, R03, R04, and R05 substantially, but R02 has low Urdu-only precision and two grade-0 results. These five queries do not establish a whole-benchmark winner; unjudged chunks and absent saved text limit stronger content-level conclusions.
