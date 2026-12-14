import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowDown,
  ArrowRight,
  ArrowUpRight,
  BookOpenText,
  Check,
  CircleHelp,
  Command,
  Database,
  FileText,
  Globe2,
  History,
  Languages,
  LoaderCircle,
  Search,
  Sparkles,
  UploadCloud,
  X,
  Trash2,
} from "lucide-react";

const EXAMPLES = [
  { label: "English", query: "How does the internet work?", language: "en" },
  { label: "Roman Urdu", query: "internet kya hai aur kaise kaam karta hai", language: "roman" },
  { label: "Urdu", query: "انٹرنیٹ کیا ہے اور کیسے کام کرتا ہے؟", language: "ur" },
];

async function fetchJson(path, options) {
  const response = await fetch(`/api${path}`, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload.detail || payload.message || `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return payload;
}

function formatScore(value) {
  const score = Number(value);
  return Number.isFinite(score) ? score.toFixed(4) : "—";
}

function languageLabel(language) {
  if (["ur", "urdu"].includes(language)) return "Urdu";
  if (["en", "english"].includes(language)) return "English";
  if (language === "roman_urdu") return "Roman Urdu";
  if (language === "mixed") return "Mixed";
  return language || "Unknown";
}

function directionFor(language) {
  if (["ur", "urdu"].includes(language)) return "rtl";
  if (language === "mixed") return "auto";
  return "ltr";
}

function makeExcerpt(text, maxCharacters = 240) {
  const compactText = (text || "").replace(/\s+/g, " ").trim();
  const characters = Array.from(compactText);
  if (characters.length <= maxCharacters) return compactText;

  const visible = characters.slice(0, maxCharacters);
  const lastSpace = visible.lastIndexOf(" ");
  const cutAt = lastSpace >= maxCharacters * 0.75 ? lastSpace : maxCharacters;
  return `${characters.slice(0, cutAt).join("").trimEnd()}…`;
}

function StatCard({ icon: Icon, label, value, detail }) {
  return (
    <article className="stat-card">
      <span className="stat-icon"><Icon size={18} strokeWidth={1.8} /></span>
      <div className="stat-copy">
        <span className="stat-label">{label}</span>
        <strong>{value}</strong>
        <span className="stat-detail">{detail}</span>
      </div>
    </article>
  );
}

function formatTimestamp(value) {
  if (!value) return "";
  const parsed = new Date(value.replace(" ", "T") + (value.endsWith("Z") ? "" : "Z"));
  return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleString();
}

function ResultCard({ result, index }) {
  const language = result.language || result.document_language;
  const source = result.source || "Corpus source";
  const sourceLabel = source === "uploaded" ? "Uploaded document" : source;
  const sourceUrl = result.source_url;
  const title = result.document_name || result.document_title || "Untitled document";
  const isUrdu = ["ur", "urdu"].includes(language);

  return (
    <article className="result-card" style={{ "--result-index": index }}>
      <div className="result-topline">
        <span className={`language-badge language-${isUrdu ? "ur" : "en"}`}>
          <span className="language-dot" />
          {languageLabel(language)}
        </span>
        <span className="result-score"><Sparkles size={13} /> {formatScore(result.score)} <span>score</span></span>
      </div>

      <h3 className="result-title" dir={directionFor(language)} lang={isUrdu ? "ur" : "en"}>
        {title}
      </h3>
      <div className="excerpt-block">
        <span className="excerpt-label">PASSAGE EXCERPT</span>
        <p className={`result-excerpt ${isUrdu ? "urdu-text" : ""}`} dir={directionFor(language)} lang={isUrdu ? "ur" : "en"}>
          {result.text ? makeExcerpt(result.text) : "No text preview is available for this result."}
        </p>
      </div>

      {result.text && (
        <details className="full-text-details">
          <summary>Read full passage <span>({Array.from(result.text).length.toLocaleString()} characters)</span></summary>
          <p className={`full-result-text ${isUrdu ? "urdu-text" : ""}`} dir={directionFor(language)} lang={isUrdu ? "ur" : "en"}>
            {result.text}
          </p>
        </details>
      )}

      <div className="result-footer">
        <span className="source-label"><BookOpenText size={14} /> SOURCE <strong>{sourceLabel}</strong></span>
        {sourceUrl ? (
          <a className="source-link" href={sourceUrl} target="_blank" rel="noreferrer">
            Open source <ArrowUpRight size={14} />
          </a>
        ) : (
          <span className="chunk-id">{result.chunk_id}</span>
        )}
      </div>
    </article>
  );
}

export default function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [submittedQuery, setSubmittedQuery] = useState("");
  const [searchState, setSearchState] = useState("idle");
  const [searchError, setSearchError] = useState("");
  const [health, setHealth] = useState({ loading: true, healthy: false, indexLoaded: false });
  const [stats, setStats] = useState(null);
  const [statsState, setStatsState] = useState("loading");
  const [statsError, setStatsError] = useState("");
  const [history, setHistory] = useState([]);
  const [historyState, setHistoryState] = useState("loading");
  const [historyError, setHistoryError] = useState("");
  const [historyClearing, setHistoryClearing] = useState(false);
  const [uploadFile, setUploadFile] = useState(null);
  const [uploadState, setUploadState] = useState("idle");
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadMessage, setUploadMessage] = useState("");
  const uploadInputRef = useRef(null);

  const loadBackendStatus = useCallback(async () => {
    const [healthResult, statsResult] = await Promise.allSettled([
      fetchJson("/health"),
      fetchJson("/stats"),
    ]);

    if (healthResult.status === "fulfilled") {
      const healthData = healthResult.value;
      setHealth({
        loading: false,
        healthy: healthData.status === "healthy",
        indexLoaded: Boolean(healthData.index_loaded),
      });
    } else {
      setHealth({ loading: false, healthy: false, indexLoaded: false });
    }

    if (statsResult.status === "fulfilled") {
      setStats(statsResult.value);
      setStatsState("ready");
      setStatsError("");
    } else {
      setStatsState("error");
      setStatsError(statsResult.reason?.message || "Could not load statistics.");
    }
  }, []);

  const loadHistory = useCallback(async () => {
    try {
      const data = await fetchJson("/history?limit=20");
      setHistory(Array.isArray(data.searches) ? data.searches : []);
      setHistoryState("ready");
      setHistoryError("");
    } catch (error) {
      setHistoryState("error");
      setHistoryError(error.message || "Could not load search history.");
    }
  }, []);

  useEffect(() => {
    loadBackendStatus();
    loadHistory();
    const timer = window.setInterval(loadBackendStatus, 30000);
    return () => window.clearInterval(timer);
  }, [loadBackendStatus, loadHistory]);

  const canSearch = query.trim().length > 0 && searchState !== "loading";
  const resultCountLabel = useMemo(() => {
    if (searchState === "loading") return "Searching the corpus";
    if (searchState !== "success") return "Ready when you are";
    return `${results.length} ${results.length === 1 ? "result" : "results"} found`;
  }, [results.length, searchState]);

  async function runSearch(searchText) {
    const cleanQuery = searchText.trim();
    if (!cleanQuery || searchState === "loading") return;

    setQuery(cleanQuery);
    setSubmittedQuery(cleanQuery);
    setSearchState("loading");
    setSearchError("");
    setResults([]);

    try {
      const data = await fetchJson("/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: cleanQuery, top_k: 5 }),
      });
      setResults(Array.isArray(data.results) ? data.results : []);
      setSearchState("success");
      await Promise.all([loadHistory(), loadBackendStatus()]);
    } catch (error) {
      setSearchError(error.message || "Something went wrong while searching.");
      setSearchState("error");
    }
  }

  function handleSearch(event) {
    event?.preventDefault();
    return runSearch(query);
  }

  function repeatSearch(item) {
    setQuery(item.query_text);
    return runSearch(item.query_text);
  }

  async function clearHistory() {
    if (historyClearing) return;
    setHistoryClearing(true);
    setHistoryError("");
    try {
      await fetchJson("/history", { method: "DELETE" });
      setHistory([]);
      await loadBackendStatus();
    } catch (error) {
      setHistoryError(error.message || "Could not clear search history.");
    } finally {
      setHistoryClearing(false);
    }
  }

  function chooseExample(example) {
    setQuery(example.query);
    setSubmittedQuery("");
    setResults([]);
    setSearchState("idle");
    setSearchError("");
  }

  function clearSearch() {
    setQuery("");
    setSubmittedQuery("");
    setResults([]);
    setSearchState("idle");
    setSearchError("");
  }

  function handleUploadSelection(event) {
    const file = event.target.files?.[0] || null;
    setUploadFile(file);
    setUploadProgress(0);
    setUploadMessage("");
    if (!file) {
      setUploadState("idle");
      return;
    }

    const extension = file.name.split(".").pop()?.toLowerCase();
    if (!["pdf", "docx", "txt"].includes(extension)) {
      setUploadState("error");
      setUploadMessage("Choose a PDF, DOCX, or TXT file.");
      setUploadFile(null);
      event.target.value = "";
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      setUploadState("error");
      setUploadMessage("Files must be 10 MB or smaller.");
      setUploadFile(null);
      event.target.value = "";
      return;
    }
    setUploadState("ready");
  }

  function uploadDocument(event) {
    event.preventDefault();
    if (!uploadFile || uploadState === "uploading") return;

    setUploadState("uploading");
    setUploadProgress(0);
    setUploadMessage("");

    const formData = new FormData();
    formData.append("file", uploadFile);
    const request = new XMLHttpRequest();
    request.open("POST", "/api/upload");
    request.upload.onprogress = (progressEvent) => {
      if (progressEvent.lengthComputable) {
        setUploadProgress(Math.round((progressEvent.loaded / progressEvent.total) * 100));
      }
    };
    request.onerror = () => {
      setUploadState("error");
      setUploadMessage("Could not reach the upload service. Check that the backend is running.");
    };
    request.onload = () => {
      let payload = {};
      try {
        payload = JSON.parse(request.responseText);
      } catch {
        payload = {};
      }

      if (request.status < 200 || request.status >= 300) {
        setUploadState("error");
        setUploadMessage(payload.detail || `Upload failed (${request.status}).`);
        return;
      }

      setUploadState("success");
      setUploadProgress(100);
      setUploadMessage(`${payload.document_name} is ready to search · ${payload.total_chunks} ${payload.total_chunks === 1 ? "passage" : "passages"} indexed.`);
      setUploadFile(null);
      if (uploadInputRef.current) uploadInputRef.current.value = "";
      loadBackendStatus();
    };
    request.send(formData);
  }

  const totalChunks = stats?.total_chunks?.toLocaleString() || "—";
  const canonicalChunks = stats?.canonical_chunks?.toLocaleString() || "—";
  const uploadedDocuments = stats?.uploaded_documents?.toLocaleString() || "—";
  const totalSearches = stats?.total_searches?.toLocaleString() || "—";
  const englishChunks = stats?.languages?.en?.toLocaleString() || "—";
  const urduChunks = stats?.languages?.ur?.toLocaleString() || "—";
  const mixedChunks = stats
    ? (stats.languages?.mixed ?? 0).toLocaleString()
    : "—";
  const languageStatsDetail = statsState === "loading"
    ? "Loading language statistics…"
    : statsState === "error"
      ? `Statistics unavailable: ${statsError}`
      : `English ${englishChunks} · Urdu ${urduChunks} · Mixed ${mixedChunks}`;

  return (
    <div className="app-shell">
      <header className="site-header">
        <a className="brand" href="#top" aria-label="Raabta home">
          <span className="brand-mark"><Languages size={20} strokeWidth={2.1} /></span>
          <span className="brand-name">raabta<span>.</span></span>
          <span className="brand-divider" />
          <span className="brand-caption">SEARCH, CONNECTED</span>
        </a>
        <div className={`backend-status ${health.healthy && health.indexLoaded ? "is-online" : "is-offline"}`} role="status">
          <span className="status-indicator" />
          <span>{health.loading ? "Connecting" : health.healthy && health.indexLoaded ? "Search online" : "Backend offline"}</span>
          {health.healthy && health.indexLoaded && <Check size={14} />}
        </div>
        <nav className="section-nav" aria-label="Main sections">
          <a href="#dashboard">Dashboard</a>
          <a href="#search-history">Search history</a>
        </nav>
      </header>

      <main id="top">
        <section className="hero-section">
          <div className="hero-grid" aria-hidden="true" />
          <div className="hero-content">
            <div className="eyebrow"><span className="eyebrow-line" /> BILINGUAL KNOWLEDGE, ONE SEARCH <span className="eyebrow-line" /></div>
            <h1>Find meaning<br /><span>across languages.</span></h1>
            <p className="hero-description">Search knowledge in English, Urdu, or the words in between.</p>

            <form className="search-form" onSubmit={handleSearch}>
              <div className="search-input-wrap">
                <Search className="search-input-icon" size={21} />
                <input
                  aria-label="Search in English, Urdu, or Roman Urdu"
                  autoComplete="off"
                  dir="auto"
                  maxLength={1000}
                  onChange={(event) => setQuery(event.target.value)}
                  placeholder="Ask a question in English, اردو, or Roman Urdu..."
                  value={query}
                />
                {query && (
                  <button className="input-clear" type="button" onClick={clearSearch} aria-label="Clear search">
                    <X size={18} />
                  </button>
                )}
                <span className="keyboard-hint"><Command size={12} /> K</span>
              </div>
              <div className="search-actions">
                <span className="search-helper"><Globe2 size={14} /> English <span>·</span> اردو <span>·</span> Roman Urdu</span>
                <div className="action-buttons">
                  {(query || results.length > 0 || searchState === "error") && (
                    <button className="clear-button" type="button" onClick={clearSearch}>Clear</button>
                  )}
                  <button className="search-button" type="submit" disabled={!canSearch}>
                    {searchState === "loading" ? <LoaderCircle className="spin" size={17} /> : <Search size={17} />}
                    <span>{searchState === "loading" ? "Searching" : "Search"}</span>
                    {searchState !== "loading" && <ArrowRight size={16} />}
                  </button>
                </div>
              </div>
            </form>

            <div className="examples-row">
              <span className="examples-label">TRY</span>
              {EXAMPLES.map((example) => (
                <button
                  className="example-chip"
                  dir={example.language === "ur" ? "rtl" : "ltr"}
                  key={example.language}
                  onClick={() => chooseExample(example)}
                  type="button"
                >
                  {example.label === "Urdu" && <span lang="ur">{example.query}</span>}
                  {example.label !== "Urdu" && example.query}
                  <ArrowDown size={12} />
                </button>
              ))}
            </div>
          </div>
          <div className="hero-aside" aria-hidden="true">
            <div className="orbit orbit-one" />
            <div className="orbit orbit-two" />
            <div className="orbit-center"><Languages size={28} /></div>
            <span className="orbit-tag tag-english">EN</span>
            <span className="orbit-tag tag-urdu" dir="rtl" lang="ur">اردو</span>
            <span className="orbit-tag tag-roman">RU</span>
          </div>
        </section>

        <section className="stats-section dashboard-section" id="dashboard" aria-label="Dashboard">
          <div className="section-heading">
            <div>
              <span className="section-kicker">DASHBOARD</span>
              <h2>Your search at a glance.</h2>
            </div>
            <div className="dashboard-tags">
              <span className="retrieval-tag"><span className="retrieval-dot" /> {stats?.retrieval_method || "BM25"} INDEX</span>
              <span className={`retrieval-tag dashboard-health ${health.healthy && health.indexLoaded ? "health-ready" : "health-down"}`} role="status">
                <span className="retrieval-dot" /> API {health.loading ? "CHECKING" : health.healthy && health.indexLoaded ? "HEALTHY" : "UNAVAILABLE"}
              </span>
            </div>
          </div>
          <div className="stats-grid">
            <StatCard icon={Database} label="Canonical chunks" value={canonicalChunks} detail="Original searchable corpus" />
            <StatCard icon={FileText} label="Uploaded documents" value={uploadedDocuments} detail="Stored in this search workspace" />
            <StatCard icon={BookOpenText} label="Indexed chunks" value={totalChunks} detail={languageStatsDetail} />
            <StatCard icon={History} label="Searches performed" value={totalSearches} detail="Recorded searches · clearable below" />
          </div>
          <div className="dashboard-activity">
            <div className="activity-heading"><div><span className="section-kicker">RECENT ACTIVITY</span><h3>Latest searches</h3></div><a href="#search-history">View all history <ArrowRight size={14} /></a></div>
            {historyState === "loading" && <p className="panel-message">Loading recent activity…</p>}
            {historyState === "error" && <p className="panel-message panel-error">{historyError}</p>}
            {historyState === "ready" && history.length === 0 && <p className="panel-message">No searches recorded yet.</p>}
            {historyState === "ready" && history.slice(0, 5).map((item) => (
              <button className="activity-row" key={item.id} onClick={() => repeatSearch(item)} type="button">
                <span className="activity-query" dir="auto">{item.query_text}</span><span>{item.result_count} results</span><time>{formatTimestamp(item.created_at)}</time>
              </button>
            ))}
          </div>
          {statsState === "error" && <p className="panel-message panel-error" role="alert">Dashboard statistics are unavailable: {statsError}</p>}
        </section>

        <section className="history-section" id="search-history" aria-labelledby="history-title">
          <div className="section-heading">
            <div><span className="section-kicker">YOUR RECENT SEARCHES</span><h2 id="history-title">Search history.</h2></div>
            <button className="history-clear" disabled={historyClearing || history.length === 0} onClick={clearHistory} type="button">
              {historyClearing ? <LoaderCircle className="spin" size={15} /> : <Trash2 size={15} />}{historyClearing ? "Clearing…" : "Clear history"}
            </button>
          </div>
          {historyState === "loading" && <div className="loading-state"><LoaderCircle className="spin" size={20} /> Loading search history…</div>}
          {historyState === "error" && <div className="message-card error-card" role="alert"><span className="message-symbol">!</span><div><h3>History is unavailable.</h3><p>{historyError}</p></div><button className="retry-button" onClick={loadHistory} type="button">Retry <ArrowRight size={14} /></button></div>}
          {historyState === "ready" && historyError && <p className="panel-message panel-error" role="alert">{historyError}</p>}
          {historyState === "ready" && history.length === 0 && <div className="empty-state"><span className="empty-icon"><History size={21} /></span><div><h3>No searches yet.</h3><p>Successful searches will appear here, ready to run again.</p></div></div>}
          {historyState === "ready" && history.length > 0 && <div className="history-list">
            {history.map((item) => <article className="history-row" key={item.id}>
              <div className="history-query-wrap"><button className="history-query" dir="auto" onClick={() => repeatSearch(item)} type="button">{item.query_text}</button><span className="history-meta">{item.detected_language?.replace("_", " ") || "Language unavailable"} · {item.result_count} {item.result_count === 1 ? "result" : "results"}</span></div>
              <time>{formatTimestamp(item.created_at)}</time><button className="history-run" onClick={() => repeatSearch(item)} type="button">Search again <ArrowRight size={14} /></button>
            </article>)}
          </div>}
        </section>

        <section className="upload-section" aria-labelledby="upload-title">
          <div className="upload-copy">
            <span className="section-kicker">YOUR KNOWLEDGE BASE</span>
            <h2 id="upload-title">Add a document to search.</h2>
            <p>Upload a PDF, Word document, or UTF-8 text file. Its extracted passages join the search index while the original corpus stays intact.</p>
          </div>
          <form className="upload-form" onSubmit={uploadDocument}>
            <div className="upload-controls">
              <input
                accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain"
                className="visually-hidden"
                id="document-upload"
                onChange={handleUploadSelection}
                ref={uploadInputRef}
                type="file"
              />
              <label className="upload-picker" htmlFor="document-upload">
                {uploadFile ? <FileText size={18} /> : <UploadCloud size={19} />}
                <span>{uploadFile ? uploadFile.name : "Choose a document"}</span>
              </label>
              <button className="upload-button" disabled={!uploadFile || uploadState === "uploading"} type="submit">
                {uploadState === "uploading" ? <LoaderCircle className="spin" size={16} /> : <UploadCloud size={16} />}
                {uploadState === "uploading" ? "Uploading" : "Upload & index"}
              </button>
            </div>
            <span className="upload-hint">PDF, DOCX, or TXT · up to 10 MB</span>
            {uploadState === "uploading" && (
              <div className="upload-progress-wrap" role="progressbar" aria-label="Upload progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow={uploadProgress}>
                <div className="upload-progress-track"><span style={{ width: `${uploadProgress}%` }} /></div>
                <span>{uploadProgress}%</span>
              </div>
            )}
            {uploadMessage && (
              <div className={`upload-feedback upload-${uploadState}`} role={uploadState === "error" ? "alert" : "status"}>
                {uploadState === "success" && <Check size={15} />}
                {uploadState === "error" && <X size={15} />}
                <span>{uploadMessage}</span>
              </div>
            )}
          </form>
        </section>

        <section className="results-section" aria-live="polite">
          <div className="results-heading">
            <div>
              <span className="section-kicker">SEARCH RESULTS</span>
              <h2>{searchState === "success" ? <>Results for <span className="query-echo" dir="auto">“{submittedQuery}”</span></> : "Explore the collection"}</h2>
            </div>
            <span className="results-count">{resultCountLabel}</span>
          </div>

          {searchState === "idle" && (
            <div className="empty-state welcome-state">
              <span className="empty-icon"><CircleHelp size={22} /></span>
              <div>
                <h3>Your next answer could be in another language.</h3>
                <p>Enter a question above or choose an example to start searching across the collection.</p>
              </div>
            </div>
          )}

          {searchState === "loading" && (
            <div className="loading-state" role="status">
              <span className="loading-mark"><LoaderCircle className="spin" size={22} /></span>
              <span>Searching across {totalChunks} passages…</span>
            </div>
          )}

          {searchState === "error" && (
            <div className="message-card error-card" role="alert">
              <span className="message-symbol">!</span>
              <div><h3>We couldn’t complete that search.</h3><p>{searchError}</p></div>
              <button type="button" className="retry-button" onClick={handleSearch}>Try again <ArrowRight size={15} /></button>
            </div>
          )}

          {searchState === "success" && results.length === 0 && (
            <div className="empty-state no-results-state">
              <span className="empty-icon"><Search size={21} /></span>
              <div>
                <h3>No matching passages found.</h3>
                <p>Try a broader phrase, a different spelling, or switch between Urdu, Roman Urdu, and English.</p>
              </div>
            </div>
          )}

          {searchState === "success" && results.length > 0 && (
            <div className="result-list">
              {results.map((result, index) => <ResultCard index={index} key={`${result.chunk_id}-${index}`} result={result} />)}
            </div>
          )}
        </section>
      </main>

      <footer className="site-footer">
        <a className="footer-brand" href="#top"><span className="brand-mark small"><Languages size={15} /></span> raabta<span>.</span></a>
        <span>Connecting ideas across English and Urdu.</span>
        <span className="footer-version">FYP SEARCH MVP <span>·</span> {health.indexLoaded ? "INDEX READY" : "INDEX OFFLINE"}</span>
      </footer>
    </div>
  );
}
