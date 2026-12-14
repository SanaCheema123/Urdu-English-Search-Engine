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


---

# Second-stage analysis: corpus text and content relevance

This section enriches the preceding report using the listed chunk IDs and their records in `backend/data/corpus/chunks/all_chunks.jsonl`. The earlier report is preserved verbatim above. The saved relevance grades are reproduced as-is; the content assessments below are explanatory observations, not new grades or changes to the human judgments.

The result CSV stores no text. Full chunk text and corpus metadata are provided in the appendix below. Text is shown once per unique chunk ID; the tables link every query/method/rank occurrence to that text. Corpus text may start or end mid-section because chunks are excerpts.

## Text-grounded assessment of all compared top-five results

Saved numeric grades and judgment status are shown verbatim. The existing evaluation treats grades >=1 as relevant, grade 0 as irrelevant, and blank as unjudged. Direct/partial/unrelated descriptions below are this read-only content analysis, not a reinterpretation or change of the saved grades. Content observations for unjudged chunks are provisional.

### R01: computer kaise kaam karta hai

| Method | Rank | Chunk ID | Saved grade/status | Content assessment from full text | Full text |
|---|---:|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_computer_chunk_31` | 1 / JUDGED | Partial answer: defines computers and catalogs device types, but gives little explanation of the operating steps. | [open](#text-en_wiki_computer_chunk_31) |
| Current production RRF-BM25 | 2 | `en_wiki_computer_chunk_45` | 2 / JUDGED | Direct/strong answer: explains software, programs, instructions, and how programs control computer operation. | [open](#text-en_wiki_computer_chunk_45) |
| Current production RRF-BM25 | 3 | `ur_wiki_computer_chunk_9` | 1 / JUDGED | Partial answer: discusses computer history and stored-program concepts, with some operational context. | [open](#text-ur_wiki_computer_chunk_9) |
| Current production RRF-BM25 | 4 | `ur_wiki_computer_chunk_15` | 2 / JUDGED | Direct answer: says programs contain instructions that computers follow to perform requested tasks. | [open](#text-ur_wiki_computer_chunk_15) |
| Current production RRF-BM25 | 5 | `en_wiki_computer_chunk_21` | 0 / JUDGED | Unrelated to the question: this passage is mainly the history and development of early stored-program computers. | [open](#text-en_wiki_computer_chunk_21) |
| Urdu-only BM25 | 1 | `ur_wiki_computer_chunk_5` | 2 / JUDGED | Direct answer: describes input, instructions, processing, storage, and analysis. | [open](#text-ur_wiki_computer_chunk_5) |
| Urdu-only BM25 | 2 | `ur_wiki_computer_chunk_17` | 2 / JUDGED | Direct but technical answer: describes machine instructions and how programs/data are represented and stored. | [open](#text-ur_wiki_computer_chunk_17) |
| Urdu-only BM25 | 3 | `ur_wiki_computer_chunk_15` | 2 / JUDGED | Direct answer: says programs contain instructions that computers follow to perform requested tasks. | [open](#text-ur_wiki_computer_chunk_15) |
| Urdu-only BM25 | 4 | `ur_wiki_computer_chunk_14` | 1 / JUDGED | Partial answer: contrasts computer execution with human reasoning and gives a worked arithmetic example. | [open](#text-ur_wiki_computer_chunk_14) |
| Urdu-only BM25 | 5 | `ur_wiki_computer_chunk_1` | 2 / JUDGED | Direct general answer: defines a computer and explains that programs enable it to perform tasks. | [open](#text-ur_wiki_computer_chunk_1) |

### R02: internet kya hai aur kaise kaam karta hai

| Method | Rank | Chunk ID | Saved grade/status | Content assessment from full text | Full text |
|---|---:|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_internet_chunk_38` | 2 / JUDGED | Partial answer to the combined question: explains protocols, IP addressing, and network data exchange, but the visible passage is technical and does not give a simple overview. | [open](#text-en_wiki_internet_chunk_38) |
| Current production RRF-BM25 | 2 | `en_wiki_internet_chunk_31` | 1 / JUDGED | Partial/background answer: focuses on Internet standards and administration (IETF/ICANN), rather than a basic explanation of connection flow. | [open](#text-en_wiki_internet_chunk_31) |
| Current production RRF-BM25 | 3 | `ur_wiki_internet_chunk_11` | 2 / JUDGED | Relevant but partial: explains ICANN, unique names/addresses, and the Internet as a decentralized network; it does not fully explain end-to-end data transfer. | [open](#text-ur_wiki_internet_chunk_11) |
| Current production RRF-BM25 | 4 | `ur_wiki_internet_chunk_1` | Unjudged / UNJUDGED | Text appears directly responsive: defines the Internet as an interconnected global network and names packet switching/IP as the way data is transferred. It is unjudged in the supplied results. | [open](#text-ur_wiki_internet_chunk_1) |
| Current production RRF-BM25 | 5 | `ur_wiki_internet_chunk_10` | Unjudged / UNJUDGED | Text appears partially responsive: describes IP routing, network interconnection, and service-provider topology. It is unjudged in the supplied results. | [open](#text-ur_wiki_internet_chunk_10) |
| Urdu-only BM25 | 1 | `ur_wiki_internet_chunk_11` | 2 / JUDGED | Relevant but partial: explains ICANN, unique names/addresses, and the Internet as a decentralized network; it does not fully explain end-to-end data transfer. | [open](#text-ur_wiki_internet_chunk_11) |
| Urdu-only BM25 | 2 | `ur_wiki_computer_chunk_5` | 0 / JUDGED | Unrelated: defines computer operation, not the Internet. | [open](#text-ur_wiki_computer_chunk_5) |
| Urdu-only BM25 | 3 | `ur_wiki_science_chunk_42` | 0 / JUDGED | Unrelated: discusses philosophy/methodology of science, not Internet connectivity. | [open](#text-ur_wiki_science_chunk_42) |
| Urdu-only BM25 | 4 | `ur_wiki_internet_chunk_10` | Unjudged / UNJUDGED | Text appears partially responsive: describes IP routing, network interconnection, and service-provider topology. It is unjudged in the supplied results. | [open](#text-ur_wiki_internet_chunk_10) |
| Urdu-only BM25 | 5 | `ur_wiki_internet_chunk_1` | Unjudged / UNJUDGED | Text appears directly responsive: defines the Internet as an interconnected global network and names packet switching/IP as the way data is transferred. It is unjudged in the supplied results. | [open](#text-ur_wiki_internet_chunk_1) |

### R03: zaraat kya hai aur iski ahmiyat kya hai

| Method | Rank | Chunk ID | Saved grade/status | Content assessment from full text | Full text |
|---|---:|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_education_chunk_25` | 0 / JUDGED | Unrelated: Education passage, not agriculture. | [open](#text-en_wiki_education_chunk_25) |
| Current production RRF-BM25 | 2 | `ur_wiki_agriculture_chunk_9` | 1 / JUDGED | Partial answer: describes agriculture types and livestock/shifting cultivation; it supports the topic but does not chiefly explain agriculture?s importance. | [open](#text-ur_wiki_agriculture_chunk_9) |
| Current production RRF-BM25 | 3 | `en_wiki_education_chunk_26` | 0 / JUDGED | Unrelated: Education passage, not agriculture. | [open](#text-en_wiki_education_chunk_26) |
| Current production RRF-BM25 | 4 | `ur_wiki_agriculture_chunk_4` | 1 / JUDGED | Partial answer: gives a broad definition/scope and history of agriculture, with limited direct discussion of its importance. | [open](#text-ur_wiki_agriculture_chunk_4) |
| Current production RRF-BM25 | 5 | `en_wiki_education_chunk_42` | 0 / JUDGED | Unrelated: Education passage, not agriculture. | [open](#text-en_wiki_education_chunk_42) |
| Urdu-only BM25 | 1 | `ur_wiki_agriculture_chunk_9` | 1 / JUDGED | Partial answer: describes agriculture types and livestock/shifting cultivation; it supports the topic but does not chiefly explain agriculture?s importance. | [open](#text-ur_wiki_agriculture_chunk_9) |
| Urdu-only BM25 | 2 | `ur_wiki_agriculture_chunk_4` | 1 / JUDGED | Partial answer: gives a broad definition/scope and history of agriculture, with limited direct discussion of its importance. | [open](#text-ur_wiki_agriculture_chunk_4) |
| Urdu-only BM25 | 3 | `ur_wiki_agriculture_chunk_8` | 1 / JUDGED | Partial answer: historical discussion connects agriculture with state capacity and civilization, but is not a concise definition. | [open](#text-ur_wiki_agriculture_chunk_8) |
| Urdu-only BM25 | 4 | `ur_wiki_agriculture_chunk_1` | 2 / JUDGED | Direct answer: defines agriculture and explains its role in food, materials, livelihoods, and human development. | [open](#text-ur_wiki_agriculture_chunk_1) |
| Urdu-only BM25 | 5 | `ur_wiki_agriculture_chunk_17` | 1 / JUDGED | Partial answer: covers agricultural production systems and occupational risks, rather than the query?s basic definition/importance. | [open](#text-ur_wiki_agriculture_chunk_17) |

### R04: hayatiyat mein kya parhaya jata hai

| Method | Rank | Chunk ID | Saved grade/status | Content assessment from full text | Full text |
|---|---:|---|---|---|---|
| Current production RRF-BM25 | 1 | `en_wiki_history_chunk_3` | 0 / JUDGED | Unrelated: historical material does not explain biology or what is studied in it. | [open](#text-en_wiki_history_chunk_3) |
| Current production RRF-BM25 | 2 | `ur_wiki_biology_chunk_4` | 2 / JUDGED | Direct answer: lists biology branches and describes anatomy and other fields of study. | [open](#text-ur_wiki_biology_chunk_4) |
| Current production RRF-BM25 | 3 | `en_wiki_education_chunk_42` | 0 / JUDGED | Unrelated: general Education material, not biology. | [open](#text-en_wiki_education_chunk_42) |
| Current production RRF-BM25 | 4 | `ur_wiki_biology_chunk_6` | 2 / JUDGED | Direct answer: lists biology-related fields such as ecology, biotechnology, immunology, and pathology. | [open](#text-ur_wiki_biology_chunk_6) |
| Current production RRF-BM25 | 5 | `en_wiki_education_chunk_41` | 0 / JUDGED | Unrelated: discusses educational philosophy and teaching methods, not biology subject content. | [open](#text-en_wiki_education_chunk_41) |
| Urdu-only BM25 | 1 | `ur_wiki_biology_chunk_4` | 2 / JUDGED | Direct answer: lists biology branches and describes anatomy and other fields of study. | [open](#text-ur_wiki_biology_chunk_4) |
| Urdu-only BM25 | 2 | `ur_wiki_biology_chunk_6` | 2 / JUDGED | Direct answer: lists biology-related fields such as ecology, biotechnology, immunology, and pathology. | [open](#text-ur_wiki_biology_chunk_6) |
| Urdu-only BM25 | 3 | `ur_wiki_biology_chunk_8` | 2 / JUDGED | Direct answer: describes areas including developmental, evolutionary, marine biology, and bioinformatics. | [open](#text-ur_wiki_biology_chunk_8) |
| Urdu-only BM25 | 4 | `ur_wiki_biology_chunk_9` | Unjudged / UNJUDGED | Appears relevant: lists biology subfields and describes what several study. Unjudged in the supplied results. | [open](#text-ur_wiki_biology_chunk_9) |
| Urdu-only BM25 | 5 | `ur_wiki_biology_chunk_5` | 2 / JUDGED | Direct answer: defines anatomy, cell biology, physiology, genetics, ecology, and other areas of biology. | [open](#text-ur_wiki_biology_chunk_5) |

### R05: tajdeed pazeer tawanai kya hoti hai

| Method | Rank | Chunk ID | Saved grade/status | Content assessment from full text | Full text |
|---|---:|---|---|---|---|
| Current production RRF-BM25 | 1 | `ur_wiki_energy_chunk_5` | 0 / JUDGED | Unrelated: the passage covers sound, geothermal energy, and potential energy, not renewable energy as asked. | [open](#text-ur_wiki_energy_chunk_5) |
| Current production RRF-BM25 | 2 | `en_wiki_renewable_energy_chunk_58` | 0 / JUDGED | Unrelated: this is largely a list of references/topics/external links; mentioning renewable energy is not an explanation. | [open](#text-en_wiki_renewable_energy_chunk_58) |
| Current production RRF-BM25 | 3 | `ur_wiki_renewable_energy_chunk_1` | 2 / JUDGED | Direct answer: defines renewable energy and gives natural sources and uses. | [open](#text-ur_wiki_renewable_energy_chunk_1) |
| Current production RRF-BM25 | 4 | `en_wiki_renewable_energy_chunk_1` | 2 / JUDGED | Direct answer: defines renewable energy and gives major types and applications. | [open](#text-en_wiki_renewable_energy_chunk_1) |
| Current production RRF-BM25 | 5 | `ur_wiki_renewable_energy_chunk_2` | 1 / JUDGED | Partial answer: reports adoption and electricity-share statistics, not the core definition. | [open](#text-ur_wiki_renewable_energy_chunk_2) |
| Urdu-only BM25 | 1 | `ur_wiki_renewable_energy_chunk_1` | 2 / JUDGED | Direct answer: defines renewable energy and gives natural sources and uses. | [open](#text-ur_wiki_renewable_energy_chunk_1) |
| Urdu-only BM25 | 2 | `ur_wiki_renewable_energy_chunk_2` | 1 / JUDGED | Partial answer: reports adoption and electricity-share statistics, not the core definition. | [open](#text-ur_wiki_renewable_energy_chunk_2) |
| Urdu-only BM25 | 3 | `ur_wiki_renewable_energy_chunk_3` | 1 / JUDGED | Partial answer: discusses deployment, cost, and contribution of renewable energy. | [open](#text-ur_wiki_renewable_energy_chunk_3) |
| Urdu-only BM25 | 4 | `ur_wiki_renewable_energy_chunk_4` | 1 / JUDGED | Partial answer: describes targets, feasibility, benefits, and policy context. | [open](#text-ur_wiki_renewable_energy_chunk_4) |
| Urdu-only BM25 | 5 | `ur_wiki_renewable_energy_chunk_5` | 1 / JUDGED | Partial answer: discusses public support and policy barriers, not the definition. | [open](#text-ur_wiki_renewable_energy_chunk_5) |

## Error-source assessment

### Confirmed by the retrieved text and saved judgments

- **Ranking errors are present.** R02 Urdu-only ranks judged-irrelevant Computer and Science chunks at 2?3, while a corpus chunk that defines the Internet and packet switching appears at rank 4 but is unjudged. R05 RRF ranks judged-irrelevant energy/reference-list passages at 1?2 before direct renewable-energy definitions at 3?4. R03 and R04 RRF similarly return grade-0 Education/History passages among top results while relevant Urdu agriculture/biology passages are retrieved.
- **The corpus contains direct-answer evidence for each query topic.** Computer operation, Internet definition/transfer, agriculture, biology fields, and renewable-energy definition appear in retrieved chunks. These cases do not show a missing-topic corpus problem, though coverage of every query facet varies by chunk.
- **Chunk boundaries and mixed passages affect evidence quality.** Examples include the computer-type catalog in `en_wiki_computer_chunk_31`, the reference/link list in `en_wiki_renewable_energy_chunk_58`, and the sound/geothermal/potential-energy material in `ur_wiki_energy_chunk_5`. These are visible corpus-content properties, not inferred from the rank alone.
- **R02 has an evaluation evidence gap.** Urdu-only returns two grade-0 chunks, two unjudged Internet chunks, and one grade-2 Internet chunk. The unjudged `ur_wiki_internet_chunk_1` text is a direct definition with packet switching, but its saved grade remains blank. This textual reading does not change judged coverage or any metric.

### Plausible but unconfirmed causes

- **Query normalization may contribute**, especially where Roman Urdu is expanded into multiple English and Urdu-script variants. However, the saved result rows do not record the actual per-query variant list or per-variant rankings, so this report cannot prove that a particular normalization caused R02/R04 false positives.
- **Vocabulary mismatch may contribute.** Roman Urdu spellings and Urdu-script/canonical terminology must align with corpus wording. Some ranked material uses broad terms such as ?energy,? ?education,? and ?biology,? while the query requests a specific concept or operation. The text confirms topical mismatch in those results; it does not identify which query token caused the match.
- **BM25 term-frequency/length effects are a plausible ranking mechanism**, but the available files do not include per-term contributions or a controlled rerun. The rank order is confirmed; the internal reason for each score is not.
- **Corpus limitations are a secondary plausible factor.** Mid-topic chunk boundaries and broad encyclopedia sections can dilute relevance. But direct answer chunks are present in the inspected corpus, so absence of relevant material is not a confirmed cause here.

No source code, corpus records, benchmark, judgments, or experiment outputs were changed. No experiment was regenerated.

## Corpus records: full text and metadata

Each record below contains the exact `text` value from the canonical JSONL corpus, alongside its metadata and all occurrences in the compared top fives.

<details id="text-en_wiki_computer_chunk_31">
<summary><code>en_wiki_computer_chunk_31</code> ? Computer (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Current production RRF-BM25 / rank 1 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_computer_chunk_31</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Computer</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Computer</td></tr>
<tr><td><code>page_id</code></td><td>7878457</td></tr>
<tr><td><code>revision_id</code></td><td>1388456382</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>30</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and the like, this term is no longer used) gaming computer all-in-one pc nettop (small form factor pcs, mini pcs) home theater pc keyboard computer portable computer thin client internet appliance laptop computer desktop replacement computer gaming laptop rugged laptop 2-in-1 pc ultrabook chromebook subnotebook smartbook netbook mobile computer tablet computer smartphone ultra-mobile pc pocket pc palmtop pc handheld pc pocket computer wearable computer smartwatch smartglasses single-board computer plug computer stick pc programmable logic controller computer-on-module system on module system in a package system-on-chip (also known as an application processor or ap if it lacks circuitry such as radio circuitry) microcontroller === unconventional computers === a computer does not need to be electronic, nor even have a processor, nor ram, nor even a hard disk. while popular usage of the word &quot;computer&quot; is synonymous with a personal electronic computer, a typical modern definition of a computer is: &quot;a device that computes, especially a programmable [usually] electronic machine that performs high-speed mathematical or logical operations or that assembles, stores, correlates, or otherwise processes information.&quot; according to this definition, any device that processes information qualifies as a computer. == hardware == the term hardware covers all tangible physical parts of a computer.</pre>

</details>

<details id="text-en_wiki_computer_chunk_45">
<summary><code>en_wiki_computer_chunk_45</code> ? Computer (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Current production RRF-BM25 / rank 2 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_computer_chunk_45</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Computer</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Computer</td></tr>
<tr><td><code>page_id</code></td><td>7878457</td></tr>
<tr><td><code>revision_id</code></td><td>1388456382</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>44</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and cryptography applications, as well as with other so-called &quot;embarrassingly parallel&quot; tasks. == software == software consists of the encoded information that determines a computer&#x27;s operation, such as data or instructions on how to process the data. in contrast to the physical hardware from which the system is built, software is immaterial. software includes computer programs, libraries and related non-executable data, such as online documentation or digital media. it is often divided into system software and application software. both software and hardware are key parts of a modern computer. firmware is a subset of software that is used to control physical hardware, such as with bios rom in an ibm pc compatible computer. === programs === the defining feature of modern computers which distinguishes them from all other machines is that they can be programmed. some type of instructions (the program) can be given to the computer, and it will process them. modern computers based on the von neumann architecture often have machine code in the form of an imperative programming language. in practical terms, a computer program may be just a few instructions or extend to many millions of instructions, as do the programs for word processors and web</pre>

</details>

<details id="text-ur_wiki_computer_chunk_9">
<summary><code>ur_wiki_computer_chunk_9</code> ? کمپیوٹر (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Current production RRF-BM25 / rank 3 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_9</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>8</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">اصل میں کمپیوٹر کی اصطلاح تو ایک ایسے شخص کے لیے استعمال کی جاتی تھی کہ جو حساب کتاب رکھ سکتا ہو (دیکھیےانسانی کمپیوٹر) اور اکثر وہ شخص ایسا کسی ریاضیاتی اختراع مثلا حسابگر یا کسی اور بنیادی پیمائشی آلے وغیرہ کی مدد سے کرتا تھا یا ہے۔ کچھ میکانیکی اختراعات ایسی بھی استعمال کی جاتی رہی ہیں جن کو کمپیوٹر کی انتہائی ابتدائی شکل یا اس کی جانب پیش رفت تو کہا جا سکتا ہے مگر ان کو آج کی تعریف کے مطابق کمپیوٹر تصور نہیں کیا جا سکتا کیونکہ ان میں کوئی قابل پروگرام (programmable) طرز ناپید تھی۔ ان کی مثالوں میں گنتارا (abacus)، حسابی پیمانہ (slide rule)، اسطرلاب، انٹیکتیرا آلیہ (antikythera mechanism) اور مسلمان سائنسدانوں کے بنائے ہوئے متعدد آلات بھی شامل کیے جا سکتے ہیں، (دیکھیےمسلم سائنسدان)۔ == ذخیرۂ پروگرام == شمارندی برمجہ (computer programming) اور شمارندی برنامج (computer program) ذخیرۂ پروگرام (program storage) کسی بھی کمپیوٹر کی ہدایات اور پروگرامز کو ذخیرہ کرنے کی استعداد کو کہا جاتا ہے اور ایک کمپیوٹر کی سب سے اہم خصوصیت ہی یہ تسلیم کی جاتی ہے کہ اس کو برمجہ (programmed) کیا جا سکتا ہے۔ یعنی اس سے مراد یہ ہے کہ ان آلات (کمپیوٹروں) میں ہدایات (پروگرامز)</pre>

</details>

<details id="text-ur_wiki_computer_chunk_15">
<summary><code>ur_wiki_computer_chunk_15</code> ? کمپیوٹر (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Current production RRF-BM25 / rank 4 / saved grade 2; R01 / Urdu-only BM25 / rank 3 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_15</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>14</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">ہدایات سے نکالے گا۔ بس یہ فرق (سوچنے کا) کمپیوٹر اور انسان میں ایسا ہے جس کی بنا پر کمپیوٹر مکمل خود مختار نہیں ہوتے۔ == کمپیوٹر پروگرامکمپیوٹر پر ہم جو بھی کام کرتے ہیں اس کے پیچھے ایک کمپیوٹر پروگرام یا پروگرام موجود ہوتا ہے جس میں وہ ہدایات دی گئی ہوتی ہیں جن پر چل کر کمپیوٹر ہمارے مطلوبہ کام انجام دیتا ہے۔ یہ ہدایات مختصر یا درجن بھر سے ہزاروں تک ہو سکتی ہیں۔ عہد حاضر کا ایک کمپیوٹر ایک ثانیے میں ایک ارب ہدایات پر کام کر سکتا ہے یا انکا اجراء کر سکتا ہے اور برسوں اس عالجے (operation) میں کوئی ایک غلطی بھی نہیں کرتا۔ == بڑے کمپیوٹر پروگرام کو تیار کرنے یا لکھنے میں شمارندی مبرمج (computer programmer) کی ایک پوری جماعت کو کام کرنا ہوتا ہے جس میں کئی سال لگ جاتے ہیں پھر بھی اس بات کا امکان باقی رہ جاتا ہے کہ شائد پروگرام توقعات کے مطابق کامل نہ ہو سکا ہو اور اس میں کوئی خامی رہ گئی ہو۔ اور اس طرح کی کوئی خامی جو کسی کمپیوٹر پروگرام میں اس کی تیاری کے دوران رہ گئی ہو اسے کھٹمل (bug) کہا جاتا ہے۔ بعض اوقات یہ کھٹمل ایسے</pre>

</details>

<details id="text-en_wiki_computer_chunk_21">
<summary><code>en_wiki_computer_chunk_21</code> ? Computer (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Current production RRF-BM25 / rank 5 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_computer_chunk_21</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Computer</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Computer</td></tr>
<tr><td><code>page_id</code></td><td>7878457</td></tr>
<tr><td><code>revision_id</code></td><td>1388456382</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>20</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">that details the computation. the theoretical basis for the stored-program computer was laid out by turing in his 1936 paper. in 1945, turing joined the national physical laboratory and began work on developing an electronic stored-program digital computer. his 1945 report &quot;proposed electronic calculator&quot; was the first specification for such a device. john von neumann at the university of pennsylvania also circulated his first draft of a report on the edvac in 1945. the manchester baby was the world&#x27;s first stored-program computer. it was built at the university of manchester in england by frederic c. williams, tom kilburn and geoff tootill, and ran its first program on 21 june 1948. it was designed as a testbed for the williams tube, the first random-access digital storage device. although the computer was described as &quot;small and primitive&quot; by a 1998 retrospective, it was the first working machine to contain all of the elements essential to a modern electronic computer. as soon as the baby had demonstrated the feasibility of its design, a project began at the university to develop it into a practically useful computer, the manchester mark 1. the mark 1 in turn quickly became the prototype for the ferranti mark</pre>

</details>

<details id="text-ur_wiki_computer_chunk_5">
<summary><code>ur_wiki_computer_chunk_5</code> ? کمپیوٹر (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Urdu-only BM25 / rank 1 / saved grade 2; R02 / Urdu-only BM25 / rank 2 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_5</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>4</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">یہ اصطلاح ایک ایسے آلہ (انگریزی: machine) کے لیے اختیار کی جاتی ہے جو معلومات کو اپنے اندر داخل کرنے کے بعد، ایک مقرر شدہ حکمت عملی کے مطابق انکا تجزیہ کر سکتا ہو۔ یعنی اس کا مطلب دوسرے الفاظ میں یہ ہوا کہ عموما کمپیوٹر بذات خود کچھ نہیں کرسکتا، بلکہ اسے بتانا اور سمجھانا پڑتا ہے کہ وہ ہماری بہم پہنچائی گئی معلومات اور ہدایات پر کیا اور کیسے کام کرے۔ کمپیوٹر ہماری جانب سے بہم پہنچائی گئی معلومات کو اکھٹا کرتا ہے، انھیں ذخیرہ کرتا ہے اور آپس میں مربوط و ہم بستہ (انگریزی: correlate) کرتا ہے۔ حسابگر اور کمپیوٹر میں اہم ترین فرق یہ ہے کہ کمپیوٹر پیچیدہ کمپیوٹر پروگرام کو اپنے اندر ذخیرہ کر سکتا ہے اور اسی خصوصیت کے باعث انسان کی مدد کے بغیر منطقی تجزیات (logical analysis) انجام دینے کی اہلیت کا حامل ہوتا ہے۔ کمپیوٹر وں نے کمپیوٹروں کے مانیٹر، کی بورڈ اور کیس کے تصور کو یکسر بدل دیا ہے۔ اگر اوپر کے بیان کو مختصر بیان کرکہ لب لباب پیش کرنے کی کوشش کی جائے تو کمپیوٹر کی دو اہم خصوصیات یوں بیان کی جا سکتی ہیں کہ یہ مخصوص انداز و ترتیب میں بہم پہنچائی گئی ہدایات یا</pre>

</details>

<details id="text-ur_wiki_computer_chunk_17">
<summary><code>ur_wiki_computer_chunk_17</code> ? کمپیوٹر (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Urdu-only BM25 / rank 2 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_17</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>16</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">لیے ایک الگ عالجہ رمز ہوگا اور ان کو آپس میں ضرب دینے کی ہدایت کے لیے ایک الگ عالجہ رمز ہوگا۔ چونکہ شمارندی یاداشت اعداد کو ہی ذخیرہ کرتی ہے اس لیے یہ ہدایات بھی اعداد میں ہی دی جاتی ہیں اور اسی وجہ سے تمام شمارندی برنامج (یعنی ہدایات کا مجموعہ) دراصل ایک قسم کا اعدادی بیان ہی ہوتا ہے۔ کمپیوٹر میں یہ برنامجات کا ذخیرہ ان بیانات (data) کے ساتھ بھی رکھا جا سکتا ہے کہ جن پر عمل کر کہ وہ کمپیوٹر کام کرتا ہے اسے اشکال فون نیومان (crux of the von neumann) سے تشبیہ دیتے ہیں۔ بعض اوقات ان برنامجات کے لیے بیانات سے الگ جگہ مخصوص ہوتی ہے اور ایسی صورت میں اسے ہاورڈ مارک 1 کمپیوٹر کی مناسبت سے تعمیر ہاورڈ (havard architecture) کہا جاتا ہے۔ گویا شمارندی برنامجات (کمپیوٹر پروگرامز) کو اعداد کی ایک طویل فہرست کی صورت میں بھی لکھا جا سکتا ہے جس کو مشینی زبان (machine language) کہتے ہیں اور ایسا پرانے کمپیوٹر میں کیا جاتا تھا۔ مگر یہ ایک بہت تھکا دینے والا کام ہوتا ہے جسے آج کل کے پیچیدہ کمپیوٹر میں انجام دینا نہایت دشوار گزار ہے، اس مشکل پر قابو پانے کے لیے ایک</pre>

</details>

<details id="text-ur_wiki_computer_chunk_14">
<summary><code>ur_wiki_computer_chunk_14</code> ? کمپیوٹر (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Urdu-only BM25 / rank 4 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_14</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>13</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">پر منطق بھی لاگو نہیں کر سکتا اور سوچ بھی نہیں سکتا۔ مثال کے طور پر اوپر والے کام کی ہدایات کو پاکر ایک کمپیوٹر اس حسابی عمل کو شائد ایک ثانیئے کے بھی کئی ہزار حصے سے قبل مکمل تو کردیگا مگر وہ کبھی اسی حسابی عمل کو کسی اور نسبتا آسان انداز میں کرنے کے بارے میں نہیں سوچے گا۔ جبکہ اگر یہی کام ایک انسان کو دے دیا جائے تو وہ اپنی سوچ استعمال کرتے ہوئے یہی حسابی عمل کسی سہل طریقے سے انجام دینے کے بارے میں سوچ سکتا ہے، مثال کے طور پر وہ کوئی ریاضیاتی صیغہ استعمال کرنے کے بارے میں سوچ سکتا ہے جس کو لاگو کر کہ یہی کام جلد اور سہولت سے انجام دیا جس کے، جیسے ایک انسان ہوگا تو وہ مندرجہ ذیل مساوات استعمال کرنے کا سوچ سکتا ہے 1+2+3+...+n=n(n+1)2اور اس متبادل راہ کے استعمال سے انسان وہی درست جواب (500500) نکال لیتا ہے جو کمپیوٹر اوپر دی گئی ہدایات سے نکالے گا۔ بس یہ فرق (سوچنے کا) کمپیوٹر اور انسان میں ایسا ہے جس کی بنا پر کمپیوٹر مکمل خود مختار نہیں ہوتے۔ == کمپیوٹر پروگرامکمپیوٹر پر ہم جو بھی کام کرتے ہیں اس کے پیچھے ایک کمپیوٹر</pre>

</details>

<details id="text-ur_wiki_computer_chunk_1">
<summary><code>ur_wiki_computer_chunk_1</code> ? کمپیوٹر (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R01 / Urdu-only BM25 / rank 5 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_computer_chunk_1</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_computer</td></tr>
<tr><td><code>topic_id</code></td><td>computer</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>کمپیوٹر</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%DA%A9%D9%85%D9%BE%DB%8C%D9%88%D9%B9%D8%B1</td></tr>
<tr><td><code>page_id</code></td><td>3476</td></tr>
<tr><td><code>revision_id</code></td><td>12393656</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>0</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">کمپیوٹر (اردو: کمپیوٹر) ایک مشین ہے جسے اس طرح پروگرام کیا جا سکتا ہے کہ وہ خودکار طور پر حسابی یا منطقی آپریشنز (حساب کتاب) کے سلسلے انجام دے سکے۔ جدید ڈیجیٹل الیکٹرانک کمپیوٹر عمومی نوعیت کے آپریشنز کر سکتے ہیں جنھیں پروگرامز کہا جاتا ہے۔ یہ پروگرام کمپیوٹرز کو مختلف قسم کے کام انجام دینے کے قابل بناتے ہیں۔ کمپیوٹر سسٹم کی اصطلاح ایک مکمل کمپیوٹر کی طرف اشارہ کر سکتی ہے جس میں ہارڈ ویئر، آپریٹنگ سسٹم، سافٹ ویئر اور بیرونی آلات شامل ہوتے ہیں جو مکمل آپریشن کے لیے ضروری ہوتے ہیں؛ یا ایسے کمپیوٹرز کے گروپ کو بیان کر سکتی ہے جو آپس میں منسلک ہوں اور ایک ساتھ کام کرتے ہوں، جیسے کہ کمپیوٹر نیٹ ورک یا کمپیوٹر کلسٹر۔ کمپیوٹرز کنٹرول سسٹمز کے طور پر وسیع پیمانے پر صنعتی اور صارف مصنوعات میں استعمال ہوتے ہیں، جن میں خاص مقصد کے سادہ آلات جیسے مائیکروویو اوون اور ریموٹ کنٹرول اور صنعتی مشینیں جیسے کہ صنعتی روبوٹ شامل ہیں۔ کمپیوٹرز عمومی مقصد کے آلات کے مرکز میں ہیں جیسے کہ ذاتی کمپیوٹرز اور موبائل آلات جیسے اسمارٹ فونز۔ کمپیوٹرز انٹرنیٹ کو تقویت دیتے ہیں، جو اربوں کمپیوٹرز اور صارفین کو آپس میں جوڑتا ہے۔ ابتدائی کمپیوٹرز</pre>

</details>

<details id="text-en_wiki_internet_chunk_38">
<summary><code>en_wiki_internet_chunk_38</code> ? Internet (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Current production RRF-BM25 / rank 1 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_internet_chunk_38</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_internet</td></tr>
<tr><td><code>topic_id</code></td><td>internet</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Internet</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Internet</td></tr>
<tr><td><code>page_id</code></td><td>14539</td></tr>
<tr><td><code>revision_id</code></td><td>1388732617</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>37</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">to other links. the protocol suite does not explicitly specify hardware methods to transfer bits, or protocols to manage such hardware, but assumes that appropriate technology is available. examples of that technology include wi-fi, ethernet, and dsl. === internet protocol === the most prominent component of the internet model is the internet protocol. ip enables internetworking, essentially establishing the internet itself. two versions of the internet protocol exist, ipv4 and ipv6. aside from the complex array of physical connections that make up its infrastructure, the internet is facilitated by bi- or multi-lateral commercial contracts (e.g., peering agreements), and by technical specifications or protocols that describe the exchange of data over the network. ==== ip addresses ==== for locating individual computers on the network, the internet provides ip addresses. ip addresses are used by the internet infrastructure to direct internet packets to their destinations. they consist of fixed-length numbers, which are found within the packet. ip addresses are generally assigned to equipment either automatically via dynamic host configuration protocol, or are configured. domain name systems convert user-inputted domain names (e.g. &quot;en.wikipedia.org&quot;) into ip addresses. ==== ipv4 ==== internet protocol version 4 (ipv4) defines an ip address as a 32-bit number. ipv4</pre>

</details>

<details id="text-en_wiki_internet_chunk_31">
<summary><code>en_wiki_internet_chunk_31</code> ? Internet (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Current production RRF-BM25 / rank 2 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_internet_chunk_31</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_internet</td></tr>
<tr><td><code>topic_id</code></td><td>internet</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Internet</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Internet</td></tr>
<tr><td><code>page_id</code></td><td>14539</td></tr>
<tr><td><code>revision_id</code></td><td>1388732617</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>30</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and success. the responsibility for the architectural design of the internet software systems has been assumed by the ietf. the ietf conducts standard-setting work groups, open to any individual, about the various aspects of internet architecture. the resulting contributions and standards are published as request for comments (rfc) documents on the ietf web site. the principal methods of networking that enable the internet are contained in specially designated rfcs that constitute the internet standards. other less rigorous documents are simply informative, experimental, or historical, or document the best current practices when implementing internet technologies. === icann === to maintain interoperability, the principal name spaces of the internet are administered by the internet corporation for assigned names and numbers (icann). icann is governed by an international board of directors drawn from across the internet technical, business, academic, and other non-commercial communities. the organization coordinates the assignment of unique identifiers for use on the internet, including domain names, ip addresses, application port numbers in the transport protocols, and many other parameters. globally unified name spaces are essential for maintaining the global reach of the internet. this role of icann distinguishes it as perhaps the only central coordinating body for the global internet.</pre>

</details>

<details id="text-ur_wiki_internet_chunk_11">
<summary><code>ur_wiki_internet_chunk_11</code> ? انٹرنیٹ (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Current production RRF-BM25 / rank 3 / saved grade 2; R02 / Urdu-only BM25 / rank 1 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_internet_chunk_11</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_internet</td></tr>
<tr><td><code>topic_id</code></td><td>internet</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>انٹرنیٹ</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%A7%D9%86%D9%B9%D8%B1%D9%86%DB%8C%D9%B9</td></tr>
<tr><td><code>page_id</code></td><td>4203</td></tr>
<tr><td><code>revision_id</code></td><td>12129763</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>10</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">یا the internet corporation for assigned names and numbers جس کا اوائل کلمات icann کیا جاتا ہے، دراصل ایک ادارہ ہے جو انٹرنیٹ یا انٹرنیٹ پر ڈومین نیم، انٹرنیٹ پروٹوکول ایڈریس، پروٹوکول پورٹ اور پیرامیٹر نمبرز سمیت یو آر آئیوں میں ہم آہنگی پیدا کرتا ہے۔ انٹرنیٹ کے درست طور پر کام کرنے کے لیے ایک یکساں اور عالمی فضائے نام (نیم اسپیس) کا ہونا لازمی ہے، یعنی ہر پتے یا ہر مواد کی جگہ کا نام ایسا ہو جو کسی دوسری جگہ نا پایاجاتا ہو۔ icann کا مرکزالقیادہ (headquarter) تو کیلیفورنیا میں ہے مگر نگہداری ؛ انٹرنیٹ کے ماہرین، تجارتکار اور غیرتجارتکار حلقوں سے آنے والے مدیران (ڈائریکٹرز) کی ایک بین الاقوامی مجلس (بورڈ) کے ذریعہ کی جاتی ہے۔ ڈمین نیم کی سب سے بالائی اور اہم ترین سطح کی ملف (فائل)، منطقہ جذر (root zone) میں تبدیلیوں کی تصویب میں امریکی حکومت اہم عمل دخل رکھتی ہے، یہ فائل، ڈومین نیم سسٹم کا قلب تصور کی جاتی ہے۔ انٹرنیٹ یا انٹرنیٹ چوں کہ ایک منقسم جالکار ہے جو آپس میں جڑے ہوئے مختلف ارادی یا رضاکار شراکوں پر مشتمل ہے، لہذا مرکزی طور پر انٹرنیٹ پہ کسی حکمران یا نگراں ادارے کا تصور موجود نہیں۔ اور اس لحاظ</pre>

</details>

<details id="text-ur_wiki_internet_chunk_1">
<summary><code>ur_wiki_internet_chunk_1</code> ? انٹرنیٹ (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Current production RRF-BM25 / rank 4 / saved grade unjudged; R02 / Urdu-only BM25 / rank 5 / saved grade unjudged</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_internet_chunk_1</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_internet</td></tr>
<tr><td><code>topic_id</code></td><td>internet</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>انٹرنیٹ</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%A7%D9%86%D9%B9%D8%B1%D9%86%DB%8C%D9%B9</td></tr>
<tr><td><code>page_id</code></td><td>4203</td></tr>
<tr><td><code>revision_id</code></td><td>12129763</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>0</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">یہ مضمون بطور خاص انٹرنیٹ کے بارے میں ہے، دیگر جالکاری تصورارت کے لیے شمارندی جالکاری اور جالبینی جالکاری کے صفحات مخصوص ہیں۔ انٹرنیٹ (انگریزی: internet)، باہم مربوط کمپیوٹر کا ایک عالمی جال (شمارندی جالکار (computer network)) ہے جو عوامی یا اجتماعی سطح پر ہر کسی کے لیے قابل دسترس و رسائی ہے۔ کمپیوٹر کا یہ جال یا نظام جالبینی دستور (internet protocol) کا استعمال کرتے ہوئے رزمی بدیل (packet switching) کے ذریعہ سے مواد (data) کو منتقل یا ارسال کرتا ہے۔ انٹرنیٹ اصل میں خود لاتعداد چھوٹے چھوٹے جالاتکار کا مجموعہ ہے جو علاقائی سطح پر پائے جاتے ہیں اور اس طرح یہ تمام یکجا ہو کر مختلف معلومات اور خدمات فراہم کرتے ہیں مثلا برقی خط، آنلائن گفتگو (online chatting)، فائلوں کا تبادلہ و منتقلی، آپس میں مربوط ویب کے صفحات اور ایک عالمی دستاویزات کا نظام یعنی ورلڈ وائڈ ویب ۔ == انٹرنیٹ اور حبالہ == یہ بات قابل توجہ ہے کہ عام سمجھ کے برعکس، انٹرنیٹ اور حبالہ یا ویب (web) آپس میں مترادف یا ہم معنی نہیں : انٹرنیٹ دراصل آپس میں موبوط شمارندی جالاتکار کا ایک مجموعہ ہے جن کو تانبے کی تاروں، بصری ریشوں (optical fibers) اور لاسلکی یعنی بے تار رابطوں یا</pre>

</details>

<details id="text-ur_wiki_internet_chunk_10">
<summary><code>ur_wiki_internet_chunk_10</code> ? انٹرنیٹ (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Current production RRF-BM25 / rank 5 / saved grade unjudged; R02 / Urdu-only BM25 / rank 4 / saved grade unjudged</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_internet_chunk_10</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_internet</td></tr>
<tr><td><code>topic_id</code></td><td>internet</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>انٹرنیٹ</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%A7%D9%86%D9%B9%D8%B1%D9%86%DB%8C%D9%B9</td></tr>
<tr><td><code>page_id</code></td><td>4203</td></tr>
<tr><td><code>revision_id</code></td><td>12129763</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>9</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">اس کی ساخت کی تجزیہ کاری کئی انداز میں کی جاتی رہی ہے۔ مثال کے طور پر، یہ تجزیہ کیا گیا ہے کہ انٹرنیٹ ip راؤٹنگ کی ترکیب اورورلڈ وائڈ ویب کے ہائپرٹیکسٹ لنکس دراصل اسکیل فری نیٹ ورکس ہیں۔ کاروباری شبکے، انٹرنیٹ ایکسچینج پوائنٹس کے ذریعہ مربوط ہوتے ہیں اور تحقیقی و علمی شراکوں میں بڑے ذیلی شراکوں کے ساتھ مربوط ہونے کا رجحان پایا جاتا ہے۔ مثلا geant gloriad internet2 janet اگر ایک شبکی تخطیطی شکل کے طور پر ظاہر کیا جائے تو انٹرنیٹ کو ایک بادل سے تشبیہ دی جاتی ہے، بادل کو سروس پرووائڈر تصور کیا جاتا ہے اور اس میں مختلف نیٹ ورکس یا تو داخل ہو رہے ہوتے ہیں (یعنی مواد اس میں آ رہا ہوتا ہے) یا پھر اس سے خارج ہو رہے ہوتے ہیں (یعنی مواد اس سروس پرووائڈر سے ارسال کیا جا رہا ہوتا ہے) === شبکی جمیعت برائے متعین اسم و اعداد === شبکی جمیعت برائے متعین اسم و اعداد یا the internet corporation for assigned names and numbers جس کا اوائل کلمات icann کیا جاتا ہے، دراصل ایک ادارہ ہے جو انٹرنیٹ یا انٹرنیٹ پر ڈومین نیم، انٹرنیٹ پروٹوکول ایڈریس، پروٹوکول پورٹ اور پیرامیٹر نمبرز سمیت یو آر آئیوں</pre>

</details>

<details id="text-ur_wiki_science_chunk_42">
<summary><code>ur_wiki_science_chunk_42</code> ? سائنس (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R02 / Urdu-only BM25 / rank 3 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_science_chunk_42</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_science</td></tr>
<tr><td><code>topic_id</code></td><td>science</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>سائنس</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B3%D8%A7%D8%A6%D9%86%D8%B3</td></tr>
<tr><td><code>page_id</code></td><td>8041</td></tr>
<tr><td><code>revision_id</code></td><td>12232145</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>41</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">طریقہ ہے جس کا حوالہ اکثر &quot;تخلیقی سائنس&quot; جیسی متنازع تحریکات کے خلاف سائنسی ارتبابیت کی بحثوں میں دیا جاتا ہے۔ فطرت پرستوں کا موقف ہے کہ فطرت اور مافوق الفطرت کے درمیان فرق کیا جانا چاہیے اور کہ سائنس کو فطری وضاحتوں تک محدود رہنا چاہیے۔ طریقیاتی فطرت پرستی کا موقف ہے کہ سائنس کو تجربی مطالعے اور انفرادی تصدیق سے سخت وابستگی کی ضرورت ہے۔ فلسفۂ سائنس کے لیے ایک سوال یہ ہے کہ سائنسی ثبوت اور نظریات کس طرح فیصلوں کا باعث بن سکتے ہیں۔ جس طرح سے &#x27;ہے-ہونا چاہیے&#x27; کا مسئلہ واضح کرتا ہے، محض حقائق ہمیں یہ نہیں بتا سکتے ہیں کہ ہمیں کیا کرنا چاہیے۔ یہ &quot;قدر کی بھرپوری&quot; کے کلیدی تصور سے تعلق رکھتا ہے: سائنسی دریافتوں کی بنیاد پر کیے جانے والے انتخابات کا انحصار اقدار پر کیسے ہوتا ہے۔ == کمیونٹی == سائنسی کمیونٹی تعامل کرنے والے سائنس دانوں کا ایک مربوط سلسلہ ہے جو سائنسی تحقیق کرتے ہیں۔ یہ کمیونٹی سائنسی شعبہ جات میں کام کرنے والے چھوٹے گروہوں پر مشتمل ہے۔ ہم رتبہ جائزہ لینے سے، مجلات اور کانفرنسوں میں بحث و گفتگو کے ذریعے، سائنس دان نتائج کی تشریح کرتے ہوئے غیر جانب داری اور تحقیقی طریقۂ کار</pre>

</details>

<details id="text-en_wiki_education_chunk_25">
<summary><code>en_wiki_education_chunk_25</code> ? Education (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Current production RRF-BM25 / rank 1 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_education_chunk_25</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_education</td></tr>
<tr><td><code>topic_id</code></td><td>education</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Education</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Education</td></tr>
<tr><td><code>page_id</code></td><td>9252</td></tr>
<tr><td><code>revision_id</code></td><td>1388007360</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>24</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and have a higher income, which allows them access to high-quality healthcare services. the social importance of education is recognized by the annual international day of education on january 24. the united nations declared the year 1970 the international education year. == role of institutions == organized institutions play a key role in various aspects of education. institutions like schools, universities, teacher training institutions, and ministries of education make up the education sector. they interact both with each other and with other stakeholders, such as parents, local communities, religious groups, non-governmental organizations, professionals in healthcare, law enforcement, media platforms, and political leaders. many people are directly involved in the education sector, like students, teachers, and school principals as well as school nurses and curriculum developers. various aspects of formal education are regulated by the policies of governmental institutions. these policies determine at what age children need to attend school and at what times classes are held as well as issues pertaining to the school environment, like infrastructure. regulations also cover the exact qualifications and requirements that teachers need to fulfill. an important aspect of education policy concerns the curriculum used for teaching at schools, colleges, and universities. a curriculum is</pre>

</details>

<details id="text-ur_wiki_agriculture_chunk_9">
<summary><code>ur_wiki_agriculture_chunk_9</code> ? زراعت (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Current production RRF-BM25 / rank 2 / saved grade 1; R03 / Urdu-only BM25 / rank 1 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_agriculture_chunk_9</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_agriculture</td></tr>
<tr><td><code>topic_id</code></td><td>agriculture</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>زراعت</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B2%D8%B1%D8%A7%D8%B9%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>15923</td></tr>
<tr><td><code>revision_id</code></td><td>9768858</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>8</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">برطانوی زرعی اصلاحات (ماڈرن ایگریکلچرل ریفارم) نے جدید زرعی اصلاحات کو متعارف کرایا، جس سے صنعتی تہذیب کو ممکن بنایا گیا۔ صنعت کے لیے پہلی شرط کم افرادی قوت کے ساتھ زیادہ پیداوار تھی، جس کے نتیجے میں غیر زرعی شعبوں کے لیے افرادی قوت کا زیادہ فیصد دستیاب ہوا۔ == زراعت کی اقسام == زراعت کی اقسام اہمیت کی حامل ہیں۔ ذریعہ معاش میں پالتو جانوروں کا انتظام کرنا شامل ہے۔ مویشیوں کے پالنے میں مویشیوں کو جگہ جگہ گھاس، چراگاہ اور پانی کی تلاش میں بھیجا جاتا ہے۔ اس قسم کی کاشتکاری صحارا، وسطی ایشیا اور ہندوستان کے کچھ حصوں کے نیم بنجر علاقوں میں کی جاتی ہے۔ کاشت کی تبدیلی کے ساتھ تمام درخت کاٹ کر جنگل کا ایک چھوٹا سا علاقہ صاف کر کے رقبہ کو جلا دیا جاتا ہے۔ یہ زمین کئی سالوں سے فصلوں کے لیے استعمال ہوتی رہی ہے۔ جب زمین کم زرخیز ہو جائے تو پھر کھیت چھوڑ دیا جاتا ہے۔ زمین کا ایک اور ٹکڑا منتخب کیا گیا ہے اور اس عمل کو دہرایا گیا ہے۔ اس قسم کی کاشت بنیادی طور پر بارانی علاقوں میں کی جاتی ہے جہاں یہ جنگل میں بہت جلد اگتی ہے۔ یہ مشق شمال مشرقی</pre>

</details>

<details id="text-en_wiki_education_chunk_26">
<summary><code>en_wiki_education_chunk_26</code> ? Education (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Current production RRF-BM25 / rank 3 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_education_chunk_26</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_education</td></tr>
<tr><td><code>topic_id</code></td><td>education</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Education</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Education</td></tr>
<tr><td><code>page_id</code></td><td>9252</td></tr>
<tr><td><code>revision_id</code></td><td>1388007360</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>25</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">pertaining to the school environment, like infrastructure. regulations also cover the exact qualifications and requirements that teachers need to fulfill. an important aspect of education policy concerns the curriculum used for teaching at schools, colleges, and universities. a curriculum is a plan of instruction or a program of learning that guides students to achieve their educational goals. the topics are usually selected based on their importance and depend on the type of school. the goals of public school curricula are usually to offer a comprehensive and well-rounded education, while vocational training focuses more on specific practical skills within a field. the curricula also cover various aspects besides the topic to be discussed, such as the teaching method, the objectives to be reached, and the standards for assessing progress. by determining the curricula, governmental institutions have a strong impact on what knowledge and skills are transmitted to the students. examples of governmental institutions include the ministry of education in india, the department of basic education in south africa, and the secretariat of public education in mexico. international organizations also play a key role in education. for instance, unesco is an intergovernmental organization that promotes education in many ways. one of its</pre>

</details>

<details id="text-ur_wiki_agriculture_chunk_4">
<summary><code>ur_wiki_agriculture_chunk_4</code> ? زراعت (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Current production RRF-BM25 / rank 4 / saved grade 1; R03 / Urdu-only BM25 / rank 2 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_agriculture_chunk_4</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_agriculture</td></tr>
<tr><td><code>topic_id</code></td><td>agriculture</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>زراعت</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B2%D8%B1%D8%A7%D8%B9%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>15923</td></tr>
<tr><td><code>revision_id</code></td><td>9768858</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>3</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">برقرار رکھنے والی مصنوعات تیار کرنا، بشمول خوراک، فائبر، جنگلاتی مصنوعات، باغبانی کی فصلیں اور ان سے متعلقہ خدمات۔&quot; زراعت کی تعریف میں قابل کاشت زراعت، خشک زراعت، باغبانی، پودوں کی نشو و نما، حیوانات اور جنگلات کے تمام اصول شامل ہیں۔ کبھی کبھی جنگلات اور زراعت کے درمیان، پرانی طویل انتظامی گردش، وسیع بمقابلہ پیچیدہ انتظامی طریقوں اور ترقی بنیادی طور پر فطرت کی طرف سے ہوتی ہے، انسان نہیں بلکہ اس کی بنیاد پر۔ اس کے باوجود، یہ خیال کیا جاتا ہے کہ جنگل (جنگل کے انتظام) اور زراعت کے درمیان میں علم کی ایک بہت بڑی تبدیلی اور اوورلیپ ہے۔ روایتی کاشتکاری میں، دونوں کو اکثر چھوٹی زمینوں پر اکٹھا کیا جاتا ہے، جس سے زرعی مہارت کی اصطلاح ملتی ہے۔ == تاریخ == زراعت دنیا کے مختلف حصوں میں آزادانہ طور پر شروع ہوئی ہے اور اس میں مختلف اقسام شامل ہیں۔ پرانی اور نئی دنیا کے کم از کم 11 مختلف خطوں کو اصل کے آزاد مراکز کے طور پر شامل کیا گیا تھا۔ جنگلی اناج کو کم از کم 105,000 سالوں سے جمع اور کھایا جاتا رہا ہے۔ تقریبا 15,000 سال پہلے بین النہرین میں پالتو جانور تھے۔ چین میں 13,500 سے 8,200 سال</pre>

</details>

<details id="text-en_wiki_education_chunk_42">
<summary><code>en_wiki_education_chunk_42</code> ? Education (en); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Current production RRF-BM25 / rank 5 / saved grade 0; R04 / Current production RRF-BM25 / rank 3 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_education_chunk_42</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_education</td></tr>
<tr><td><code>topic_id</code></td><td>education</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Education</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Education</td></tr>
<tr><td><code>page_id</code></td><td>9252</td></tr>
<tr><td><code>revision_id</code></td><td>1388007360</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>41</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">acquired as well as how personal growth takes place. it examines what factors influence educational success, how they may differ between individuals, and to what extent nature or nurture is responsible. influential psychological theories of education are behaviorism, cognitivism, and constructivism. closely related fields are the neurology of education and educational neuroscience, which are interested in the neuropsychological processes and changes brought about through learning. the sociology of education is concerned with how education leads to socialization. it examines how social factors and ideologies affect what kind of education is available to a person and how successful they are. closely related questions include how education affects different groups in society and how educational experiences can form someone&#x27;s personal identity. the sociology of education is specifically interested in the causes of inequalities, and its insights are relevant to education policy by trying to identify and mitigate factors that cause inequality. two influential schools of thought are consensus theory and conflict theory. consensus theorists hold that education benefits society as a whole by preparing people for their roles. conflict theories have a more negative outlook on the resulting inequalities and see education as a force used by the ruling class to promote</pre>

</details>

<details id="text-ur_wiki_agriculture_chunk_8">
<summary><code>ur_wiki_agriculture_chunk_8</code> ? زراعت (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Urdu-only BM25 / rank 3 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_agriculture_chunk_8</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_agriculture</td></tr>
<tr><td><code>topic_id</code></td><td>agriculture</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>زراعت</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B2%D8%B1%D8%A7%D8%B9%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>15923</td></tr>
<tr><td><code>revision_id</code></td><td>9768858</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>7</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">کرتا ہے۔ قدیم مصری، جن کی زراعت کا دارومدار دریائے نیل پر تھا، دریا کی نمائندگی کرتے تھے، اس کی پوجا کرتے تھے اور ایک عظیم عبادت میں اسے بلند کرتے تھے۔ چینی شاہی عدالت نے متعدد احکامات جاری کیے، جس میں کہا گیا: &quot;زراعت اس سلطنت کی بنیاد ہے۔&quot; مصری، بین النہرین، چینی اور انکا شہنشاہوں نے رسمی کھیتوں میں ہل چلا کر ہر ایک کے لیے ذاتی مثال قائم کی۔ قدیم حکمت کاروں، چینی گوان ژونگ اور شانگ یانگ اور ہندوستانی کوتیا نے زراعت کو فوجی طاقت کے ساتھ جوڑنے کے اصولوں کا اطلاق کیا۔ زراعت اس بات کی حد متعین کرتی ہے کہ کتنی دیر تک فوج کو جمع کیا جا سکتا ہے۔ شانگ یانگ سے مراد زراعت ہے اور ایک سے جنگ۔ زراعت کے دیوتاؤں کے وسیع انسانی فرقے میں، بہت سے دیوتا ہیں جو زراعت اور جنگ کو یکجا کرتے ہیں۔ جس طرح زراعت کے بعد کے انقلاب نے تہذیب کو تخلیق کیا اسی طرح برطانوی زرعی اصلاحات (ماڈرن ایگریکلچرل ریفارم) نے جدید زرعی اصلاحات کو متعارف کرایا، جس سے صنعتی تہذیب کو ممکن بنایا گیا۔ صنعت کے لیے پہلی شرط کم افرادی قوت کے ساتھ زیادہ پیداوار تھی، جس کے نتیجے میں غیر زرعی</pre>

</details>

<details id="text-ur_wiki_agriculture_chunk_1">
<summary><code>ur_wiki_agriculture_chunk_1</code> ? زراعت (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Urdu-only BM25 / rank 4 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_agriculture_chunk_1</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_agriculture</td></tr>
<tr><td><code>topic_id</code></td><td>agriculture</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>زراعت</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B2%D8%B1%D8%A7%D8%B9%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>15923</td></tr>
<tr><td><code>revision_id</code></td><td>9768858</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>0</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">زراعت جانوروں، پودوں، خوراک، فائبر، حیاتیاتی ایندھن، دواؤں کے پودوں اور انسانی زندگی کو برقرار رکھنے اور بڑھانے کے لیے استعمال ہونے والی دیگر مصنوعات کے لیے کاشت اور افزائش ہے۔ زراعت انسانی تہذیب کی وراثت میں ایک اہم پیشرفت تھی، مویشیوں کی کھیتی میں خوراک کی کثرت کے تعارف کے ساتھ جس نے ثقافت کی ترقی کی حوصلہ افزائی کی۔ زراعت کے مطالعہ کو زرعی سائنس کے نام سے جانا جاتا ہے۔ زراعت کی تاریخ ہزاروں سالوں پر محیط ہے ا زراعت کی ترقی بہت سے مختلف ماحول، ثقافتوں اور ٹیکنالوجیز کے ذریعے کارفرما رہی ہے اور اس کی تعریف اسی ضمن میں کی گئی ہے۔ بڑے پیمانے پر مونو کلچر فارمنگ کے لیے زرعی بنیاد پر صنعتی کاشتکاری ایک اہم طریقہ ہے۔ جدید زرعی سائنس، پودوں کی افزائش، زرعی کیمیکلز (کیڑے مار دوائیاں اور کھاد) اور تکنیکی ترقی کے بہت سے دوسرے شعبوں نے کسانوں کی پیداوار میں اضافہ کیا ہے، لیکن ساتھ ہی ساتھ وسیع پیمانے پر ماحولیاتی نقصان اور انسانی صحت پر منفی اثرات مرتب کیے ہیں۔ مویشی پالنے میں انتخابی افزائش اور جدید طریقوں نے بھی گوشت کی پیداوار میں اضافہ کیا ہے، لیکن اس نے جانوروں کی فلاح و بہبود اور اینٹی بائیوٹکس، گروتھ</pre>

</details>

<details id="text-ur_wiki_agriculture_chunk_17">
<summary><code>ur_wiki_agriculture_chunk_17</code> ? زراعت (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R03 / Urdu-only BM25 / rank 5 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_agriculture_chunk_17</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_agriculture</td></tr>
<tr><td><code>topic_id</code></td><td>agriculture</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>زراعت</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%B2%D8%B1%D8%A7%D8%B9%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>15923</td></tr>
<tr><td><code>revision_id</code></td><td>9768858</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>16</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">وجوہات میں ڈوبنا، مشینری اور موٹر گاڑیوں کے حادثات شامل ہیں۔ انٹرنیشنل لیبر آرگنائزیشن زراعت اور کاشت کاری کو &quot;تمام اقتصادی شعبوں میں سب سے خطرناک&quot; سمجھتی ہے۔ اس کا تخمینہ ہے کہ زرعی کارکنوں میں کام سے متعلق اموات کی تعداد کم از کم 170,000 سالانہ ہے، جو دوسری ملازمتوں کی اوسط شرح سے دگنا ہے۔ اس کے علاوہ، زرعی سرگرمیوں سے وابستہ اموات، چوٹیں اور بیماریاں غیر معمولی نہیں ہیں۔ تنظیم نے زراعت میں سیفٹی اینڈ ہیلتھ کنونشن، 2001ء تیار کیا، جس میں زرعی پیشے میں خطرات کی حد، ان خطرات کی روک تھام اور زراعت سے وابستہ افراد اور تنظیموں کے کردار کو حل کرنا چاہیے۔ == پیداوار == === زرعی پیداواری نظام === دستیاب وسائل اور رکاوٹوں کے لحاظ سے فصلوں کی اقسام مختلف ہوتی ہیں۔ جغرافیہ اور فارم ماحول؛ حکومتی پالیسی؛ اقتصادی، سماجی اور سیاسی دباؤ؛ اور کسان کا فلسفہ اور ثقافت زرعی پیداواری نظام پر اثر انداز ہوتے ہیں۔ کاشت کاری (یا سلیش اور جلانا) ایک ایسا نظام ہے جس میں جنگلات کو جلایا جاتا ہے، کئی سالوں کے لیے سالانہ جاری کیا جاتا ہے اور پھر فصلوں کی نسلوں کو سہارا دینے کے لیے غذائی اجزاء جاری کیے جاتے ہیں۔ اس پلاٹ کو</pre>

</details>

<details id="text-en_wiki_history_chunk_3">
<summary><code>en_wiki_history_chunk_3</code> ? History (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Current production RRF-BM25 / rank 1 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_history_chunk_3</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_history</td></tr>
<tr><td><code>topic_id</code></td><td>history</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>History</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/History</td></tr>
<tr><td><code>page_id</code></td><td>10772350</td></tr>
<tr><td><code>revision_id</code></td><td>1388858722</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>PARTIAL</td></tr>
<tr><td><code>chunk_index</code></td><td>2</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">conceptualizes and describes what happened by collecting and analysing evidence to construct narratives. these narratives cover not only how events developed over time but also why they happened and in which contexts, providing an explanation of relevant background conditions and causal mechanisms. history further examines the meaning of historical events and the underlying human motives driving them. in a slightly different sense, history refers to the past events themselves. under this interpretation, history is what happened rather than the academic field studying what happened. when used as a countable noun, a history is a representation of the past in the form of a history text. history texts are cultural products involving active interpretation and reconstruction. the narratives presented in them can change as historians discover new evidence or reinterpret already-known sources. the past itself, by contrast, is static and unchangeable. some historians focus on the interpretative and explanatory aspects to distinguish histories from chronicles, arguing that chronicles only catalogue events in chronological order, whereas histories aim at a comprehensive understanding of their causes, contexts, and consequences. history has been primarily concerned with written documents. it focused on recorded history since the invention of writing, leaving prehistory to other fields, such</pre>

</details>

<details id="text-ur_wiki_biology_chunk_4">
<summary><code>ur_wiki_biology_chunk_4</code> ? حیاتیات (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Current production RRF-BM25 / rank 2 / saved grade 2; R04 / Urdu-only BM25 / rank 1 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_biology_chunk_4</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_biology</td></tr>
<tr><td><code>topic_id</code></td><td>biology</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>حیاتیات</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AD%DB%8C%D8%A7%D8%AA%DB%8C%D8%A7%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>1586</td></tr>
<tr><td><code>revision_id</code></td><td>11467936</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>3</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">(microbiology)یامائیکروبیالوجی : یہ وہ تقسیم ہے جس میں خوردبینی جانداروں (صغرات، چھوٹے جاندار جیسے بیکٹیریا، وائرس، وغیرہ) کا مطالعہ کیا جاتا ہے۔ جرثومیات (bacteriology): خرد حیاتیات کی ذیلی شاخ جس میں جراثیم کا مطالعہ کیا جاتا ہے۔ فطریات (mycology): خرد حیاتیات کی ذیلی شاخ جس میں فطر (پھپھوند) کا مطالعہ کیا جاتا ہے۔ طفیلیات (parasitology): خرد حیاتیات کی ذیلی شاخ جس میں طفیلیوں، ان کے میزبانوں اور دونوں کے درمیان باہمی تفاعل کا مطالعہ کیا جاتا ہے۔ علم الوائرس (virology): خرد حیاتیات کی ذیلی شاخ جس میں وائرس کا مطالعہ کیا جاتا ہے۔ == شاخیں == تینوں ابواب کے ساتھ ساتھ حیاتیات کو مختلف شاخوں میں تقسیم کیا جاچکا ہے تاکہ پڑھنے میں آسانی ہو۔ وہ شاخیں یہ ہیں: شکلیات (morphology) حیاتیات کی ایک شاخ ہے جس میں جانداروں کی شکل اور ساخت کا مطالعہ کیا جاتا ہے۔ اس میں ان کی بناوٹی خصوصیات کا مطالعہ شامل ہے۔ تشریح الاعضا (anatomy) حیاتیات اور طب سے تعلق رکھنے والا ایک ایسا علم ہے جس میں جاندار (حیوان اور نبات دونوں) کے جسم کی ساخت اور اس میں موجود مختلف اعضاء کی بناوٹ کا مطالعہ کیا جاتا ہے۔ • تقابلی تشریح الاعضا (comparative anatomy) حیاتیات کے شعبہ تشریح الاعضا کی وہ شاخ</pre>

</details>

<details id="text-ur_wiki_biology_chunk_6">
<summary><code>ur_wiki_biology_chunk_6</code> ? حیاتیات (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Current production RRF-BM25 / rank 4 / saved grade 2; R04 / Urdu-only BM25 / rank 2 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_biology_chunk_6</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_biology</td></tr>
<tr><td><code>topic_id</code></td><td>biology</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>حیاتیات</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AD%DB%8C%D8%A7%D8%AA%DB%8C%D8%A7%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>1586</td></tr>
<tr><td><code>revision_id</code></td><td>11467936</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>5</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">کسی حد تک محفوظ شدہ حالت میں ملنے والی باقیات (رکاز) کا مطالعہ کیا جاتا ہے۔ ماحولیات (ecology) حیاتیات کی ایک شاخ ہے جس میں جانداروں کا ایک دوسرے اور ماحول کے مابین تفاعل کا مطالعہ کیا جاتا ہے۔ معاشرتی حیاتیات (sociobiology) حیاتیات کی ایک شاخ ہے جس میں ارتقائی حیاتیات کے اصولوں کے مطابق انسانی اور حیوانی معاشرتی رویے کا مطالعہ کیا جاتا ہے۔ حیاتی ٹیکنالوجی (biotechnology) ٹیکنالوجی اور حیاتیات کے باھم اشتراک سے حاصل ہونے والا علم یا سائنس ہے۔ مناعیات (immunology) حیاتیات اور طب کی ایک وسیع شاخ ہے جس میں تمام جانداروں کے مدافعتی نظام کی تمام پہلوؤں کا مطالعہ کیا جاتا ہے۔ علم الادویہ (pharmacology) ایسا علم جس میں ادویات کا مطالعہ کیا جاتا ہے۔ امراضیات (pathology) طب کا ایک شعبۂ اختصاص (speciality) ہے جس میں امراض کا مطالعہ کیا جاتا ہے۔ فلکی حیاتیات (astrobiology) یہ فلکیات، حیاتیات اور ارضیات کی معلومات کے مدغم استفادہ سے نمودار ہونے والا شعبہء علم ہے، جو بطورخاص زندگی کے آغاز، اس کے پھیلاؤ اور ارتقاع سے مطالق بحث کرتا ہے۔ حیاتی ہندسیات (biological engineering) یہ حیاتی طرزیات میں اصول حیاتیات اور انجینئری کے ادغام سے تشکیل پانے والا ایک ایسا شعبۂ علم ہے جس میں انجینئری کی تادیبات</pre>

</details>

<details id="text-en_wiki_education_chunk_41">
<summary><code>en_wiki_education_chunk_41</code> ? Education (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Current production RRF-BM25 / rank 5 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_education_chunk_41</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_education</td></tr>
<tr><td><code>topic_id</code></td><td>education</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Education</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Education</td></tr>
<tr><td><code>page_id</code></td><td>9252</td></tr>
<tr><td><code>revision_id</code></td><td>1388007360</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>40</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and how teachers should apply them to specific cases. the philosophy of education has a long history and was discussed in ancient greek philosophy. the term &quot;pedagogy&quot; is sometimes used as a synonym for education studies, but when understood in a more restricted sense, it refers to the subfield interested in teaching methods. it studies how the aims of education, like the transmission of knowledge or fostering skills and character traits, can be realized. it is interested in the methods and practices used for teaching in regular schools. some definitions restrict it to this domain, but in a wider sense, it covers all types of education, including forms of teaching outside schools. in this general sense, it explores how teachers can bring about experiences in learners to advance their understanding of the studied topic and how the learning itself takes place. the psychology of education studies how education happens on the mental level, specifically how new knowledge and skills are acquired as well as how personal growth takes place. it examines what factors influence educational success, how they may differ between individuals, and to what extent nature or nurture is responsible. influential psychological theories of education are behaviorism, cognitivism, and</pre>

</details>

<details id="text-ur_wiki_biology_chunk_8">
<summary><code>ur_wiki_biology_chunk_8</code> ? حیاتیات (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Urdu-only BM25 / rank 3 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_biology_chunk_8</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_biology</td></tr>
<tr><td><code>topic_id</code></td><td>biology</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>حیاتیات</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AD%DB%8C%D8%A7%D8%AA%DB%8C%D8%A7%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>1586</td></tr>
<tr><td><code>revision_id</code></td><td>11467936</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>7</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">اس عمل کا مطالعہ کیا جاتا ہے جس سے جانور اور پودے نشو و نما پاتے ہیں- • جنینیات (embryology) نشونمائی حیاتیات کا ایک ذیلی شاخ جس میں جانداروں (نباتات و حیوانات) کے نئے بننے والے بچوں کا مطالعہ کیا جاتا ہے۔ • ضعیفیات (gerontology) نشونمائی حیاتیات کی ایک ذیلی شاخ جس میں جس میں ضعیفی (aging) سے وابستہ معاشری، نفسیاتی اور حیاتیاتی پہلوؤں کا مطالعہ کیا جاتا ہے۔ ارتقائی حیاتیات (evolutionary biology) حیاتیات کی ایک ذیلی شاخ ہے جس میں ان ارتقائی طریقہ ہائے کار کے اصول و قوانین مطالعہ کیا جاتا ہے۔ بحری حیاتیات (marine biology) بحری حیاتیات کھارے اور میٹھے پانی میں پائے جانے والی حیات کے مطالعہ کو کہا جاتا ہے۔ حیاتی اطلاعیات (bioinformatics) یہ ایک نسبتا نیا مگر انتہائی تیز رفتاری سے وسیع ہونے والا شبعہء علم ہے جس میں حیاتیاتی معلومات و مواد (data) کو شمارندی ٹیکنالوجی (computer technology) کی مدد سے ذخیرہ و تجزیہ کیا جاتا ہے۔ سالماتی حیاتیات (molecular biology) حیاتیات کا سالماتی (molecular) سطح پر مطالعہ سالماتی حیاتیات کہلاتا ہے علم الاعصاب (neuroscience) اعصابی نظام (nervous system) کے مطالعے کو کہا جاتا ہے۔ حیاتی نفسیات (psychobiology) ایک ایسا علم ہے جس میں حیاتیاتی اصولوں کے مطابق ذہنی عمل و کارکردگی (نفسیات)</pre>

</details>

<details id="text-ur_wiki_biology_chunk_9">
<summary><code>ur_wiki_biology_chunk_9</code> ? حیاتیات (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Urdu-only BM25 / rank 4 / saved grade unjudged</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_biology_chunk_9</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_biology</td></tr>
<tr><td><code>topic_id</code></td><td>biology</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>حیاتیات</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AD%DB%8C%D8%A7%D8%AA%DB%8C%D8%A7%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>1586</td></tr>
<tr><td><code>revision_id</code></td><td>11467936</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>8</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">سالماتی (molecular) سطح پر مطالعہ سالماتی حیاتیات کہلاتا ہے علم الاعصاب (neuroscience) اعصابی نظام (nervous system) کے مطالعے کو کہا جاتا ہے۔ حیاتی نفسیات (psychobiology) ایک ایسا علم ہے جس میں حیاتیاتی اصولوں کے مطابق ذہنی عمل و کارکردگی (نفسیات) کا مطالعہ کیا جاتا ہے۔ ساختی حیاتیات (structural biology) سالماتی حیاتیات کی ایک شاخ جو بڑے حیاتیاتی سالمات کی شکل و طرز تعمیر کے مطالعہ سے متعلق ہے۔ زمانی حیاتیات (chronobiology) حیاتیات کی وہ شاخ ہے جس میں زندہ نامیات میں دوری مظاہر کو جانچا جاتا ہے۔ ادراکی حیاتیات (cognitive biology) حیاتیات کی شاخ جس میں انسان سمیت تمام جانداروں کے عقل و فہم کے حیاتیاتی افعال کا مطالعہ کیا جاتا ہے۔ بردی حیاتیات (cryobiology) حیاتیات کی ایک شاخ ہے جس میں جانداروں پر بہت گرے ہوئے درجہ حرارت یا بہت زیادہ سردی کے اثرات کا مطالعہ کیا جاتا ہے۔ بقائی حیاتیات (conservation biology) جانداروں کے بقا اور معدومیت کا مطالعہ حیاتی لسانیات (biolinguistics) وہ علم جس میں حیاتیات اور زبان کے ارتقا کا مطالعہ کیا جاتا ہے۔ == تفصیل == حیاتیات ایک قدرتی ان کی ساخت، تقریب میں، ترقی، اصل، ارتقا، تقسیم اور چننے سمیت زندگی اور زندہ حیاتیات، کے مطالعہ سے متعلق سائنس ہے۔ حیاتیات وسیع بہت سے</pre>

</details>

<details id="text-ur_wiki_biology_chunk_5">
<summary><code>ur_wiki_biology_chunk_5</code> ? حیاتیات (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R04 / Urdu-only BM25 / rank 5 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_biology_chunk_5</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_biology</td></tr>
<tr><td><code>topic_id</code></td><td>biology</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>حیاتیات</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AD%DB%8C%D8%A7%D8%AA%DB%8C%D8%A7%D8%AA</td></tr>
<tr><td><code>page_id</code></td><td>1586</td></tr>
<tr><td><code>revision_id</code></td><td>11467936</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>4</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">علم ہے جس میں جاندار (حیوان اور نبات دونوں) کے جسم کی ساخت اور اس میں موجود مختلف اعضاء کی بناوٹ کا مطالعہ کیا جاتا ہے۔ • تقابلی تشریح الاعضا (comparative anatomy) حیاتیات کے شعبہ تشریح الاعضا کی وہ شاخ ہے جس میں جانداروں کے مختلف انواع کے ارتقا کے دوران ان کی تشریح میں مماثلت اور اختلاف کا مطالعہ کیا جاتا ہے • نسیجیات (histology) حیوانات اور نباتات کے نسیجات یا بافتوں کی خوردبینی تشریح کا مطالعہ ہے۔ خلیائی حیاتیات (cell biology) علم حیاتیات کی ایک شاخ ہے جس میں خلیہ کے بارے میں مطالعہ کیا جاتا ہے۔ فعلیات (physiology) جانداروں کے جسم، اعضاء اور خلیات کے میکانیکی و حیاتی کیمیائی افعال کے مطالعے کو کہا جاتا ہے۔ وراثیات (genetic) وراثوں (genes) کی ساخت، ان کے افعال اور ان کے رویے کے مطالعے کو کہا جاتا ہے تصنیفیات (taxonomy) جانداروں کو نام دینے اور ان کی جماعت بندی کرنے کا علم ہے۔ معدومیات (paleontology) اس علم میں قدیم اور کسی حد تک محفوظ شدہ حالت میں ملنے والی باقیات (رکاز) کا مطالعہ کیا جاتا ہے۔ ماحولیات (ecology) حیاتیات کی ایک شاخ ہے جس میں جانداروں کا ایک دوسرے اور ماحول کے مابین تفاعل کا مطالعہ کیا جاتا ہے۔ معاشرتی</pre>

</details>

<details id="text-ur_wiki_energy_chunk_5">
<summary><code>ur_wiki_energy_chunk_5</code> ? توانائی (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Current production RRF-BM25 / rank 1 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_energy_chunk_5</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_energy</td></tr>
<tr><td><code>topic_id</code></td><td>energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>15815</td></tr>
<tr><td><code>revision_id</code></td><td>9236106</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>4</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">اس تھرتھراہٹ کو محسوس کرتا ہے جو آواز کے طور پر انسانی کان تک پہنچتی ہیں۔ یہ خلل لہروں کی شکل میں ہوا جیسے میڈیم سے ہوتا ہوا ہمارے کان کے پردے تک پہنچتا ہے۔ کان کے پردے تک پہنچنے پر، یہ تھرتھراہٹ برقی سگنلز میں تبدیل ہو کر دماغ کو بھیجی جاتی ہیں، جسے ہم آواز کی حس سے تعبیر کرتے ہیں۔ ==== جیوتھرمل توانائی ==== جیوتھرمل توانائی یا ارضی حرارتی توانائی وہ قسم ہے جو قدرتی معدنیات کے زوال اور زمین کے آتش فشاں عمل سے حاصل ہوتی ہے اور یہ حرارتی توانائی کی ایک مثال ہے۔ = ممکنہ یا مخفی توانائی = === ممکنہ توانائی === مخفی یا ممکنہ توانائی (potential energy) کسی چیز یا اشیاء کے نظام میں ذخیرہ شدہ توانائی ہے۔ مخفی توانائی حرکی توانائی کی زیادہ واضح شکل میں تبدیل ہو سکتی ہے۔ مخفی توانائی کا تعین دیے گئے فارمولے سے کیا جاتا ہے۔ p.e. = m*g*h مخفی توانائی اور حرکی توانائی دونوں مکینیکل توانائی بناتے ہیں۔ مکینیکل توانائی کا تعین درج ذیل فارمولے سے کیا جاتا ہے۔ m.e. = p.e. + k.e = mgh + 1/2 *(m)*(v^2) === مکنہ توانائی کی مختلف اقسام === ==== کشش ثقل کی ممکنہ توانائی ==== کشش ثقل</pre>

</details>

<details id="text-en_wiki_renewable_energy_chunk_58">
<summary><code>en_wiki_renewable_energy_chunk_58</code> ? Renewable energy (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Current production RRF-BM25 / rank 2 / saved grade 0</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_renewable_energy_chunk_58</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Renewable energy</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Renewable_energy</td></tr>
<tr><td><code>page_id</code></td><td>25784</td></tr>
<tr><td><code>revision_id</code></td><td>1389395963</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>57</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>128</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">and production of fossil fuels thermal energy storage – technologies to store thermal energy list of countries by renewable electricity production list of renewable energy companies by country list of renewable energy journals list of renewable energy topics by country and territory renewable heat – application of renewable energy == references == === sources === &quot;renewable power generation costs in 2019&quot; (pdf). irena. 2020. &quot;renewable capacity statistics 2020&quot;. irena. 2020. &quot;renewable energy statistics 2020&quot;. irena. 2020. == external links == energypedia – a wiki platform for collaborative knowledge exchange on renewable energy in developing countries renewable energy conference – a global platform for industry professionals, academics, and policymakers to exchange knowledge and discuss advancements in renewable energy technologies, with a focus on innovation, sustainability, and future energy solutions.</pre>

</details>

<details id="text-ur_wiki_renewable_energy_chunk_1">
<summary><code>ur_wiki_renewable_energy_chunk_1</code> ? قابل تجدید توانائی (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Current production RRF-BM25 / rank 3 / saved grade 2; R05 / Urdu-only BM25 / rank 1 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_renewable_energy_chunk_1</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>قابل تجدید توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D9%82%D8%A7%D8%A8%D9%84_%D8%AA%D8%AC%D8%AF%DB%8C%D8%AF_%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>77593</td></tr>
<tr><td><code>revision_id</code></td><td>5789724</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>0</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">قابل تجدید توانائی سے مراد ایسی توانائی ہے جو مختلف قدرتی ذرائع مثلا سورج کی روشنی، ہوا بارش اور لہروں وغیرہ سے حاصل ہوتی ہے۔ قابل تجدید توانائی قابل تجدید وسائل سے حاصل ہونے والی توانائی ہے جو قدرتی طور پر انسانی وقت کے پیمانے پر دوبارہ بھر جاتی ہے۔ قابل تجدید وسائل میں سورج کی روشنی، ہوا، پانی کی حرکت اور زمین کی اندرونی حرارت شامل ہیں۔[2][3] اگرچہ زیادہ تر قابل تجدید توانائی کے ذرائع پائیدار ہیں، لیکن کچھ ذرائع پائیدار نہیں ہیں۔ مثال کے طور پر، کچھ بائیو ماس ذرائع کو استحصال کی موجودہ شرحوں پر غیر پائیدار سمجھا جاتا ہے۔[4][5] قابل تجدید توانائی اکثر بجلی پیدا کرنے، گرم کرنے اور ٹھنڈا کرنے کے لیے استعمال ہوتی ہے۔ قابل تجدید توانائی کے منصوبے عام طور پر بڑے پیمانے پر ہوتے ہیں، لیکن یہ دیہی اور دور دراز علاقوں اور ترقی پزیر ممالک کے لیے بھی موزوں ہوتے ہیں، جہاں انسانی ترقی میں توانائی اکثر اہم ہوتی ہے۔[6][7] قابل تجدید توانائی کو اکثر مزید برقی پیداوار کے ساتھ استعمال کیا جاتا ہے، جس کے کئی فائدے ہیں: بجلی حرارت یا اشیاء کو موثر طریقے سے حرکت دے سکتی ہے اور استعمال کے لحاظ سے صاف ستھری ہے۔[8][9] 2011 سے</pre>

</details>

<details id="text-en_wiki_renewable_energy_chunk_1">
<summary><code>en_wiki_renewable_energy_chunk_1</code> ? Renewable energy (en); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Current production RRF-BM25 / rank 4 / saved grade 2</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>en_wiki_renewable_energy_chunk_1</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>en</td></tr>
<tr><td><code>document_title</code></td><td>Renewable energy</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://en.wikipedia.org/wiki/Renewable_energy</td></tr>
<tr><td><code>page_id</code></td><td>25784</td></tr>
<tr><td><code>revision_id</code></td><td>1389395963</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>0</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">renewable energy (also called green energy) is energy made from renewable natural resources that are replenished on a human timescale. the most widely used renewable energy types are solar energy, wind power, bioenergy/biomass, and hydropower. bioenergy and geothermal power are also significant in some countries. renewable energy installations can be large or small and are suited for both urban and rural areas. renewable energy is often deployed together with further electrification. this has several benefits: electricity can move heat and vehicles efficiently and is clean at the point of consumption. variable renewable energy sources are those that have a fluctuating nature, such as wind power and solar power. in contrast, controllable renewable energy sources include dammed hydroelectricity, bioenergy, or geothermal power. for an energy to be renewable, it must be an endless source. nuclear power is therefore not considered renewable, due to its reliance on non-renewable fuel. renewable energy systems have rapidly become more efficient and cheaper over the past 40 years. a large majority of newly installed worldwide electricity capacity is now renewable. renewable energy sources, such as solar and wind power, have seen significant cost reductions over the past decade, making them more competitive with traditional fossil fuels.</pre>

</details>

<details id="text-ur_wiki_renewable_energy_chunk_2">
<summary><code>ur_wiki_renewable_energy_chunk_2</code> ? قابل تجدید توانائی (ur); 2 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Current production RRF-BM25 / rank 5 / saved grade 1; R05 / Urdu-only BM25 / rank 2 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_renewable_energy_chunk_2</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>قابل تجدید توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D9%82%D8%A7%D8%A8%D9%84_%D8%AA%D8%AC%D8%AF%DB%8C%D8%AF_%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>77593</td></tr>
<tr><td><code>revision_id</code></td><td>5789724</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>1</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">تجدید توانائی کو اکثر مزید برقی پیداوار کے ساتھ استعمال کیا جاتا ہے، جس کے کئی فائدے ہیں: بجلی حرارت یا اشیاء کو موثر طریقے سے حرکت دے سکتی ہے اور استعمال کے لحاظ سے صاف ستھری ہے۔[8][9] 2011 سے 2021 تک، قابل تجدید توانائی عالمی بجلی کی فراہمی کے 20 فیصد سے 28 فیصد تک بڑھ گئی۔ حجری توانائی (کوئلہ، پیٹرول، گیس وغیرہ) کا استعمال 68 فیصد سے 62 فیصد اور جوہری توانائی کا استعمال 12 فیصد سے 10 فیصد تک سکڑ گیا۔ پن بجلی کا حصہ 16 فیصد سے کم ہو کر 15 فیصد ہو گیا جبکہ سورج اور ہوا سے حاصل ہونے والی بجلی 2 فیصد سے بڑھ کر 10 فیصد ہو گئی۔ بایوماس اور جیوتھرمل توانائی 2 فیصد سے 3 فیڈد تک بڑھ گئی۔ 135 ممالک میں 3,146 گیگا واٹ کے منصوبے نصب ہیں، جبکہ 156 ممالک میں قابل تجدید توانائی کے شعبے کو منظم کرنے کے لیے قوانین موجود ہیں۔[10] [11] 2021 میں، چین نے قابل تجدید بجلی میں عالمی اضافے کے تقریبا نصف کا حصہ لیا۔[12] عالمی سطح پر قابل تجدید توانائی کی صنعتوں کے ساتھ 10 ملین سے زیادہ ملازمتیں وابستہ ہیں، شمسی فوٹوولٹکس سب سے بڑا قابل تجدید آجر ہے۔[13] قابل تجدید</pre>

</details>

<details id="text-ur_wiki_renewable_energy_chunk_3">
<summary><code>ur_wiki_renewable_energy_chunk_3</code> ? قابل تجدید توانائی (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Urdu-only BM25 / rank 3 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_renewable_energy_chunk_3</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>قابل تجدید توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D9%82%D8%A7%D8%A8%D9%84_%D8%AA%D8%AC%D8%AF%DB%8C%D8%AF_%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>77593</td></tr>
<tr><td><code>revision_id</code></td><td>5789724</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>2</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">قابل تجدید بجلی میں عالمی اضافے کے تقریبا نصف کا حصہ لیا۔[12] عالمی سطح پر قابل تجدید توانائی کی صنعتوں کے ساتھ 10 ملین سے زیادہ ملازمتیں وابستہ ہیں، شمسی فوٹوولٹکس سب سے بڑا قابل تجدید آجر ہے۔[13] قابل تجدید توانائی کے نظام زیادہ تیزی سے موثر اور سستے ہوتے جا رہے ہیں اور توانائی کی کل کھپت میں ان کا حصہ بڑھ رہا ہے، [14] دنیا بھر میں نئی ​​نصب شدہ بجلی کی صلاحیت کی ایک بڑی اکثریت قابل تجدید ہے۔[15] زیادہ تر ممالک میں، فوٹو وولٹک شمسی یا ساحلی ہوا سب سے سستی نئی پیدا کردہ بجلی ہے۔[16] دنیا بھر میں بہت سی قوموں کے پاس پہلے سے ہی قابل تجدید توانائی موجود ہے جو ان کی کل توانائی کی فراہمی میں 20 فیصد سے زیادہ کا حصہ ڈالتی ہے۔ کچھ اپنی نصف سے زیادہ بجلی قابل تجدید ذرائع سے پیدا کرتی ہیں۔[17] کچھ ممالک اپنی تمام تر بجلی قابل تجدید توانائی کا استعمال کرتے ہوئے پیدا کرتے ہیں۔[18] قومی قابل تجدید توانائی کی منڈیوں کے 2020 اور اس کے بعد بھی مضبوطی سے ترقی کرنے کا امکان ہے۔[19] iea کے مطابق، 2050 تک خالص صفر اخراج حاصل کرنے کے لیے، عالمی بجلی کی پیداوار کا 90% قابل</pre>

</details>

<details id="text-ur_wiki_renewable_energy_chunk_4">
<summary><code>ur_wiki_renewable_energy_chunk_4</code> ? قابل تجدید توانائی (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Urdu-only BM25 / rank 4 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_renewable_energy_chunk_4</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>قابل تجدید توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D9%82%D8%A7%D8%A8%D9%84_%D8%AA%D8%AC%D8%AF%DB%8C%D8%AF_%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>77593</td></tr>
<tr><td><code>revision_id</code></td><td>5789724</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>3</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>200</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">ہیں۔[18] قومی قابل تجدید توانائی کی منڈیوں کے 2020 اور اس کے بعد بھی مضبوطی سے ترقی کرنے کا امکان ہے۔[19] iea کے مطابق، 2050 تک خالص صفر اخراج حاصل کرنے کے لیے، عالمی بجلی کی پیداوار کا 90% قابل تجدید ذرائع سے پیدا کرنے کی ضرورت ہوگی۔[20] کچھ مطالعات سے پتہ چلتا ہے کہ تمام شعبوں مثلا بجلی، حرارت، نقل و حمل اور صنعت میں 100 فیصد قابل تجدید توانائی کی عالمی منتقلی قابل عمل اور اقتصادی طور پر قابل عمل ہے۔[21][22][23] قابل تجدید توانائی کے وسائل وسیع جغرافیائی علاقوں میں موجود ہیں، جیواشم ایندھن کے برعکس، جو محدود تعداد میں ممالک میں مرکوز ہیں۔ قابل تجدید توانائی اور توانائی کی کارکردگی کی ٹیکنالوجیز کی تعیناتی کے نتیجے میں اہم توانائی کی حفاظت، موسمیاتی تبدیلیوں میں تخفیف اور اقتصادی فوائد حاصل ہو رہے ہیں۔[24] تاہم قابل تجدید ذرائع کو سینکڑوں بلین ڈالر کی فوسل فیول سبسڈی کی وجہ سے روکا جا رہا ہے۔[25] بین الاقوامی رائے عامہ کے سروے میں قابل تجدید ذرائع جیسے شمسی توانائی اور ہوا کی طاقت کے لیے مضبوط حمایت حاصل ہے۔[26][27] 2022 میں بین الاقوامی توانائی ایجنسی نے ممالک سے مزید قابل تجدید ذرائع کو شامل کرنے کے لیے پالیسی، ریگولیٹری، اجازت اور مالیاتی</pre>

</details>

<details id="text-ur_wiki_renewable_energy_chunk_5">
<summary><code>ur_wiki_renewable_energy_chunk_5</code> ? قابل تجدید توانائی (ur); 1 result occurrence(s)</summary>

<p><strong>Occurrences:</strong> R05 / Urdu-only BM25 / rank 5 / saved grade 1</p>

<table>
<thead><tr><th>Metadata field</th><th>Value</th></tr></thead><tbody>
<tr><td><code>chunk_id</code></td><td>ur_wiki_renewable_energy_chunk_5</td></tr>
<tr><td><code>pair_id</code></td><td>wiki_renewable_energy</td></tr>
<tr><td><code>topic_id</code></td><td>renewable_energy</td></tr>
<tr><td><code>language</code></td><td>ur</td></tr>
<tr><td><code>document_title</code></td><td>قابل تجدید توانائی</td></tr>
<tr><td><code>source</code></td><td>Wikipedia</td></tr>
<tr><td><code>source_url</code></td><td>https://ur.wikipedia.org/wiki/%D9%82%D8%A7%D8%A8%D9%84_%D8%AA%D8%AC%D8%AF%DB%8C%D8%AF_%D8%AA%D9%88%D8%A7%D9%86%D8%A7%D8%A6%DB%8C</td></tr>
<tr><td><code>page_id</code></td><td>77593</td></tr>
<tr><td><code>revision_id</code></td><td>5789724</td></tr>
<tr><td><code>license</code></td><td>Wikipedia content; verify applicable license and attribution</td></tr>
<tr><td><code>license_reference</code></td><td>https://www.wikipedia.org/terms-of-use/</td></tr>
<tr><td><code>semantic_relevance</code></td><td>RELEVANT</td></tr>
<tr><td><code>chunk_index</code></td><td>4</td></tr>
<tr><td><code>chunk_size</code></td><td>200</td></tr>
<tr><td><code>overlap</code></td><td>40</td></tr>
<tr><td><code>word_count</code></td><td>63</td></tr>
</tbody></table>

<p><strong>Full chunk text</strong></p>
<pre dir="auto" style="white-space: pre-wrap; overflow-wrap: anywhere;">میں قابل تجدید ذرائع جیسے شمسی توانائی اور ہوا کی طاقت کے لیے مضبوط حمایت حاصل ہے۔[26][27] 2022 میں بین الاقوامی توانائی ایجنسی نے ممالک سے مزید قابل تجدید ذرائع کو شامل کرنے کے لیے پالیسی، ریگولیٹری، اجازت اور مالیاتی رکاوٹوں کو حل کرنے کے لیے کہا، تاکہ 2050 تک خالص صفر کاربن کے اخراج تک پہنچنے کا ایک بہتر موقع بن جائے۔[28]</pre>

</details>
