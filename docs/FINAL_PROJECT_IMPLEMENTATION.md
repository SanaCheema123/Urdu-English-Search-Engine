# Final Project Implementation

**Project:** Urdu-English Cross-Lingual Search Engine  
**Implementation snapshot:** 2026-12-09

This document describes the implementation present in the repository at the snapshot date. It separates the running application from the offline Phase 3 experiment and does not describe unimplemented model integrations as features.

## 1. Overview and problem statement

The project provides a local search application over a bilingual English and Urdu text corpus. Users can enter English, Urdu-script, Roman Urdu, and mixed-language queries. The retrieval layer uses lexical BM25 ranking and, for recognized Roman Urdu queries, query variants and Reciprocal Rank Fusion (RRF) to connect Roman Urdu terms to English and Urdu-script text.

The project also lets users add their own PDF, DOCX, and UTF-8 TXT files. Uploaded text is extracted, split into chunks, stored in SQLite, and included in the live search index. The React interface provides search results, upload feedback, a dashboard, and recent search history.

“Cross-lingual” describes the query and text handling in this implementation. The running system does not use a neural embedding model, a translation service, or an LLM for retrieval.

## 2. Objectives and scope

### Implemented

- Search the canonical English and Urdu corpus with BM25.
- Expand recognized Roman Urdu queries using existing English and Urdu-script mappings and merge variant rankings with RRF.
- Return result text, title, language, score, chunk identifier, and available source metadata.
- Upload, extract, chunk, persist, and search PDF, DOCX, and TXT documents alongside the canonical corpus.
- Avoid duplicate file uploads using a SHA-256 hash stored in SQLite.
- Persist successful search history and expose recent-search and clear-history API routes.
- Display corpus/index statistics, API health, recent searches, result excerpts, and full returned text in the frontend.
- Evaluate a 20-query benchmark with four Phase 3 retrieval ablations.

### Not implemented

- User accounts, authentication, per-user document collections, or access control.
- OCR for scanned or image-only PDFs.
- Neural/vector retrieval, a trained translation model, or LLM-generated answers.
- A production deployment or multi-user database service; the supplied backend uses local SQLite.
- A data-refresh pipeline for the canonical corpus.

## 3. Technology stack and observed versions

Versions below are the versions observed in the project environment on 2026-12-09. The Python requirements file names packages without version pins, so those observed Python versions are not guaranteed by `requirements.txt`.

| Area | Technology | Observed version / configuration |
|---|---|---|
| Runtime | Python | 3.11.9 |
| API | FastAPI | 0.165.0 |
| ASGI server | Uvicorn | 0.55.0 |
| Validation | Pydantic | 2.14.4 |
| Retrieval | `rank-bm25` / BM25Okapi | 0.2.2 |
| Persistence | SQLite | Python standard library `sqlite3`; database file at `backend/data/search_engine.db` by default |
| PDF extraction | PyMuPDF (`pymupdf`) | 2.2 |
| DOCX extraction | `python-docx` | 1.2.0 |
| Web UI | React / React DOM | 19.3.1 / 19.3.1 |
| Frontend build/dev server | Vite | 8.4.2 |
| React Vite plugin | `@vitejs/plugin-react` | 6.3.1 |
| UI icons | `lucide-react` | 1.89.0 |
| JavaScript runtime / package manager | Node.js / npm | 26.14.0 / 11.21.3 |

The Python requirements also list packages including Sentence Transformers, Transformers, PyTorch, FAISS, NumPy, pandas, and scikit-learn. Those packages are present in the observed environment, but the API's current search path uses `rank-bm25`; the listed machine-learning packages are not evidence of an active embedding or generative search feature.

## 4. Implemented features

- Search accepts English, Urdu script, Roman Urdu, and mixed text. The API accepts a query of 1–1000 characters and `top_k` from 1 to 20 (default 5).
- Search results include a score, language, chunk/document identity, returned text, and source/source URL where available.
- The frontend shows a short excerpt and allows opening the full returned passage. Urdu results use right-to-left text direction; mixed-language passages use automatic direction.
- Example queries and clear-search controls are present.
- PDF, DOCX, and TXT upload is capped at 10 MiB. The API checks supported extensions and basic PDF/DOCX/TXT validity, rejects duplicate content, and reports extraction or indexing failures.
- Uploaded documents and chunks persist in SQLite and are reloaded into the BM25 index at backend startup.
- Search history stores each successful search, including zero-result successful searches, and returns the most recent 20 in the frontend. Users can rerun a history item or clear all stored history.
- Dashboard cards show canonical chunks, uploaded documents, total indexed chunks, and the current stored history count, alongside backend health and recent search activity.
- Responsive layout rules are implemented in `frontend/src/styles.css`.

## 5. Backend architecture and API

The FastAPI application is created in `backend/app/main.py`. Its lifespan initializes the SQLite schema, loads the canonical JSONL corpus, loads persisted uploaded chunks, and fits a BM25 index over the canonical and uploaded records. With no uploaded documents, the fitted document list is the canonical corpus in its loader order.

Document processing is separated into extraction (`extractor.py`), normalization (`text_normalizer.py`), language detection (`language_detector.py`), chunking (`chunker.py`), and persistence (`storage.py`). Retrieval and query variant handling are in `backend/app/retrieval/bm25_search.py` and `roman_urdu_normalizer.py`.

| Method and path | Purpose | Main response / constraints |
|---|---|---|
| `GET /` | Basic backend message | `message`, `status` |
| `GET /health` | Backend/index health | `status`, `service`, `index_loaded` |
| `GET /stats` | Current index and stored search counts | `total_chunks`, `canonical_chunks`, `uploaded_chunks`, `uploaded_documents`, per-language counts, `total_searches`, retrieval and index status |
| `POST /search` | Search the index | JSON `{query, top_k}`; returns query, result count, retrieval method, and result records |
| `POST /upload` | Upload and index one file | Multipart field `file`; PDF, DOCX, TXT; maximum 10 MiB |
| `GET /history?limit=20` | Read recent successful searches | `searches`, `total_searches`; API limit range 1–100 |
| `DELETE /history` | Clear saved search history | Number deleted and resulting total |

Upload errors include unsupported type (415), duplicate content (409), oversized file (413), and invalid/unextractable content (400). Search errors include invalid request validation, empty trimmed query (400), index unavailable (503), and an internal search failure (500).

The frontend Vite development server proxies `/api/*` to `http://127.0.0.1:8000` and strips the `/api` prefix.

## 6. Frontend architecture and user workflows

The UI is a React single-page application mounted from `frontend/src/main.jsx`; the main component and workflow state are in `frontend/src/App.jsx`, with presentation rules in `frontend/src/styles.css`.

The main workflow is: enter a query or select an example, submit it to `POST /search`, inspect language/title/score/source and a short excerpt, then optionally expand the full returned text. The upload section sends a multipart request and displays file validation, progress, success, and error feedback. Dashboard and Search History sections fetch backend status/statistics and history. Clicking a history entry resubmits its query; clearing history calls the delete route.

The UI sets `dir="rtl"` for Urdu-language result text and `dir="auto"` for mixed-language text and user queries. A CSS breakpoint at 650 px adjusts the header, statistics, upload controls, and history/result layouts for narrow screens.

## 7. Database schema and upload workflow

The default database is `backend/data/search_engine.db`. The schema is initialized by `initialize_database()` in `backend/app/document_processing/storage.py`.

- `documents`: `id`, `document_name`, detected `language`, `original_text`, `normalized_text`, `source`, `sha256`, and `created_at`.
- `chunks`: `id`, `document_id` foreign key, `chunk_id`, `chunk_index`, `original_text`, and `normalized_text`. `(document_id, chunk_index)` is unique; deleting a document cascades to its chunks.
- `search_history`: `id`, `query_text`, `created_at`, `result_count`, and `detected_language`.
- A partial unique index on non-null document SHA-256 hashes prevents duplicate-content uploads.

Upload processing reads PDF text with PyMuPDF, DOCX paragraphs with `python-docx`, and UTF-8 TXT content with the standard library. It detects a broad document language label, normalizes text, and chunks it using the pipeline defaults of 200 whitespace-separated words with an overlap of 40 words. Both original and normalized text are persisted. On success, the app refreshes its in-memory index from the canonical corpus plus saved uploaded chunks. Canonical chunks are loaded from JSONL and are not copied into the uploads database.

## 8. Corpus and data sources

The canonical file is `backend/data/corpus/chunks/all_chunks.jsonl`. It contains **805 chunks**: **617 English (`en`)** and **188 Urdu (`ur`)**, drawn from **24 document titles** and **12 topic IDs** (agriculture, artificial intelligence, biology, computer, education, energy, health, history, internet, renewable energy, science, and water). Every record's `source` field is `Wikipedia` in the inspected corpus. Records include fields such as `chunk_id`, `pair_id`, `topic_id`, `language`, `document_title`, source URL, license metadata, chunk index, and text.

The loader validates JSON records, required text/language/chunk identifiers, and duplicate chunk IDs. It reads but does not rewrite the canonical file. Corpus metadata contains a Wikipedia license note and links; users redistributing corpus content should verify applicable source attribution and license terms.

## 9. BM25 and Roman Urdu processing

`BM25Search` tokenizes lowercase English words/numbers/underscores and Urdu-script spans, then builds `BM25Okapi` over each indexed chunk. For each query variant, it obtains BM25 scores, filters candidates to documents sharing at least one query token, orders candidates by BM25 score with `chunk_id` as a deterministic tie-breaker, and merges rankings using reciprocal-rank contributions `1 / (60 + rank)`. The final list is sorted by fused score and chunk ID.

Recognized Roman Urdu input can yield the original query, an English-normalized variant, an Urdu-script variant, and (when technical terms are translated) an additional Urdu query variant. The mappings are dictionaries and phrase mappings in `roman_urdu_normalizer.py`; they are rule-based, not a trained transliteration/translation model. English-only and Urdu-script-only queries retain a single query variant. Language detection for history and uploads is also rule-based.

## 10. Evaluation methodology and Phase 3 results

The completed Phase 3 experiment is recorded in:

- `backend/data/corpus/metadata/ablation_results_phase3_20261209.csv`
- `backend/data/corpus/metadata/ablation_metrics_phase3_20261209.csv`
- `backend/data/corpus/metadata/ablation_summary_phase3_20261209.csv`
- `backend/data/corpus/metadata/ablation_comparison_phase3_20261209.csv`

`backend/evaluation/run_ablation_phase3.py` evaluates the repaired 20-query benchmark (`bm25_20_query_benchmark_repaired_20261206.csv`) against 133 reviewed query/chunk judgments (`bm25_20_query_relevance_review_phase2_20261208.csv`) and the 805-chunk canonical corpus. The benchmark contains five queries in each of Roman Urdu, Urdu, English, and Cross-lingual categories. The 133 judgments are marked `REVIEWED`: 46 grade 0, 39 grade 1, and 48 grade 2. The experiment produced 400 top-five result rows and 80 per-query/per-method metric rows.

Four methods are compared:

1. **A_Current_RRF:** fuse rankings for all generated query variants.
2. **B_Urdu_Only:** rank using the Urdu-script query variant only.
3. **C_Original_Urdu_RRF:** unweighted RRF of the original and Urdu-script rankings.
4. **D_Weighted_RRF:** RRF of original and Urdu-script rankings weighted 0.25 and 0.75 respectively.

All methods use the same canonical BM25 index and top-five cutoff. The evaluation code loads judgments for metric calculation, not as ranking input. For English and Urdu-only inputs, the implementation returns the same single ranking for all four method labels.

The following are macro-averages over the 20 queries from the Phase 3 summary. Precision and nDCG are explicitly stored as lower-bound measures; values are proportions from 0 to 1.

| Method | Precision@5 lower bound | Judged-pool Recall@5 | MRR@5 | nDCG@5 lower bound | Language compliance@5 | Judged coverage@5 |
|---|---:|---:|---:|---:|---:|---:|
| A_Current_RRF | 0.6500 | 0.8532 | 0.8517 | 0.7335 | 0.6200 | 0.9900 |
| B_Urdu_Only | 0.7100 | 0.9158 | 0.9350 | 0.8061 | 0.7500 | 0.9800 |
| C_Original_Urdu_RRF | 0.7100 | 0.9153 | 0.9350 | 0.8012 | 0.7300 | 0.9600 |
| D_Weighted_RRF | 0.7000 | 0.9108 | 0.9350 | 0.7992 | 0.7500 | 0.9600 |

On this benchmark, B_Urdu_Only has the highest macro-average precision, recall, MRR, and nDCG. D_Weighted_RRF ties it on macro language compliance. This does not establish a general production winner: the benchmark is small, and the R02 Roman Urdu results expose a query-level regression. On R02, Current RRF retrieved judged relevant English Internet chunks `en_wiki_internet_chunk_38` and `en_wiki_internet_chunk_31`; Urdu Only instead placed grade-0 `ur_wiki_computer_chunk_5` and `ur_wiki_science_chunk_42` in its top five and omitted those English chunks.

The metric definitions implemented by the runner are:

- **Precision@5 lower bound:** judged relevant top-five results divided by five; unjudged top-five results contribute zero.
- **Judged-pool Recall@5:** judged relevant top-five results divided by all known relevant judgments for that query. It is recall over the reviewed pool, not the whole corpus.
- **MRR@5:** reciprocal rank of the first judged grade-1-or-2 result, or zero if none appears in the first five.
- **nDCG@5 lower bound:** graded gain `2^grade - 1`, discounted by rank; unjudged results receive zero gain.
- **Language compliance@5:** top-five results matching the benchmark's expected target-language field divided by five.
- **Judged coverage@5:** judged top-five entries divided by five.

The reviewed pool is incomplete relative to 805 corpus chunks per query. Lower-bound precision/nDCG and judged-pool recall should therefore be interpreted as evidence on this particular benchmark and judgment pool, not as exhaustive relevance estimates. There are only five queries per category, and the results do not establish performance on future queries or documents.

## 11. Automated tests and current verification

The complete backend suite was run during preparation of this document:

```text
117 passed in 5.42s
```

It covers BM25 and Roman Urdu normalization, result metadata, document extraction and chunking, SQLite storage, uploads and duplicate/invalid-file handling, canonical-only result preservation, history/dashboard API behavior, and the documented R02 retrieval regression. The frontend production build was also run:

```text
vite v8.4.2
✓ built successfully
```

These are automated backend tests and a frontend compile/build check; they are not a complete browser-based visual or accessibility test suite.

## 12. Installation and Windows PowerShell run instructions

Prerequisites matching the verified environment are Python 3.11, Node.js 26, and npm 11. In a PowerShell terminal at the project root:

```powershell
Set-Location 'C:\Users\umair\Documents\Urdu-English-Search-Engine'
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
```

Install frontend packages in the `frontend` directory using the committed lock file:

```powershell
Set-Location 'C:\Users\umair\Documents\Urdu-English-Search-Engine\frontend'
npm ci
```

Run the backend and frontend in separate terminals:

```powershell
# Backend terminal, from the project root
Set-Location 'C:\Users\umair\Documents\Urdu-English-Search-Engine'
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

```powershell
# Frontend terminal
Set-Location 'C:\Users\umair\Documents\Urdu-English-Search-Engine\frontend'
npm run dev
```

The Vite development URL is `http://127.0.0.1:5173`; its `/api` requests proxy to the backend at `http://127.0.0.1:8000`. Run backend tests from the project root with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## 13. Known limitations and future improvements

- BM25 is lexical retrieval; dictionary-based Roman Urdu expansion improves term matching but does not provide semantic embeddings or full machine translation.
- The corpus has 805 chunks and the Phase 3 benchmark has only 20 queries. Results may not generalize to other topics, spellings, dialects, or user populations.
- Relevance metrics use 133 reviewed judgments. Unjudged documents are not known to be irrelevant; the reported precision/nDCG are lower bounds and recall is judged-pool recall.
- The Urdu Only Phase 3 macro advantage includes the observed R02 regression. An automatic fallback is not established by this experiment.
- PDF extraction reads document text; scanned/image PDFs need OCR, which is not implemented. Very large files above 10 MiB are rejected.
- Language detection and Roman Urdu normalization are rule-based and have finite vocabularies. Unrecognized transliterations and code-switching may receive limited query expansion.
- Search history is local, clearable, and not an immutable lifetime counter: the dashboard total reflects currently retained history and resets when history is cleared.
- Python dependency requirements are not version-pinned. The observed environment versions above may change if dependencies are reinstalled later.
- Potential future work includes a larger independently judged benchmark, targeted tests for query-level failures, OCR where needed, improved Roman Urdu coverage, pinned dependency versions, and an authenticated multi-user deployment. These are suggestions, not implemented features.
