import hashlib
import logging
import os
import sqlite3
import tempfile
import unicodedata
import zipfile
from collections import Counter
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.app.document_processing.pipeline import process_document
from backend.app.document_processing.ocr import OCRProcessingError, OCRUnavailableError
from backend.app.document_processing.storage import (
    DEFAULT_DB_PATH,
    clear_search_history,
    get_all_chunks,
    get_document_by_sha256,
    get_recent_searches,
    get_search_count,
    initialize_database,
    save_search_history,
    save_processed_document,
)
from backend.app.document_processing.language_detector import detect_language
from backend.app.retrieval.bm25_search import BM25Search
from backend.app.retrieval.corpus_loader import load_corpus_chunks


MAX_UPLOAD_SIZE = 10 * 1024 * 1024
MAX_UPLOAD_READ_CHUNK_SIZE = 64 * 1024
MAX_DOCX_ENTRIES = 4096
MAX_DOCX_EXPANDED_SIZE = 50 * 1024 * 1024
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
logger = logging.getLogger(__name__)


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)


def _safe_filename(filename: str | None) -> str:
    name = (filename or "").strip()
    if (
        not name
        or name in {".", ".."}
        or len(name) > 240
        or any(char in name for char in ("/", "\\", ":"))
        or any(unicodedata.category(char) == "Cc" for char in name)
    ):
        raise HTTPException(status_code=400, detail="A valid filename is required.")
    return name


async def _read_upload_limited(upload_file: UploadFile) -> bytes:
    """Read no more than the configured upload limit plus one sentinel byte."""
    contents = bytearray()
    while True:
        remaining_with_sentinel = MAX_UPLOAD_SIZE - len(contents) + 1
        read_size = min(MAX_UPLOAD_READ_CHUNK_SIZE, remaining_with_sentinel)
        chunk = await upload_file.read(read_size)
        if not chunk:
            return bytes(contents)
        contents.extend(chunk)
        if len(contents) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"Files must be {MAX_UPLOAD_SIZE // (1024 * 1024)} MB or smaller.",
            )


def _validate_upload_bytes(extension: str, contents: bytes) -> None:
    if not contents:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    if extension == ".pdf" and not contents.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="The file is not a valid PDF.")

    if extension == ".docx":
        try:
            with zipfile.ZipFile(BytesIO(contents)) as archive:
                entries = archive.infolist()
                if len(entries) > MAX_DOCX_ENTRIES:
                    raise HTTPException(status_code=400, detail="The DOCX document is invalid or too large to extract safely.")
                if sum(entry.file_size for entry in entries) > MAX_DOCX_EXPANDED_SIZE:
                    raise HTTPException(status_code=400, detail="The DOCX document is invalid or too large to extract safely.")
                if any(entry.flag_bits & 0x1 for entry in entries):
                    raise HTTPException(status_code=400, detail="Encrypted DOCX documents are not supported.")
                if archive.testzip() is not None:
                    raise HTTPException(status_code=400, detail="The DOCX document is invalid.")
                names = {entry.filename for entry in entries}
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail="The file is not a valid DOCX document.",
            ) from exc
        if "[Content_Types].xml" not in names or "word/document.xml" not in names:
            raise HTTPException(
                status_code=400,
                detail="The file is not a valid DOCX document.",
            )

    if extension == ".txt":
        if b"\x00" in contents:
            raise HTTPException(status_code=400, detail="TXT files must be UTF-8 text.")
        try:
            contents.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(
                status_code=400,
                detail="TXT files must use UTF-8 encoding.",
            ) from exc


def create_app(db_path=DEFAULT_DB_PATH, corpus_path=None) -> FastAPI:
    """Create the API with a canonical corpus plus persisted uploaded chunks."""

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        initialize_database(db_path)
        refresh_search_index(application)
        yield

    application = FastAPI(
        title="Urdu-English Cross-Lingual Search Engine",
        description=(
            "Cross-lingual BM25 search with RRF-merged query variants "
            "and persistent document uploads."
        ),
        version="1.1.0",
        lifespan=lifespan,
    )

    configured_origins = [
        origin.strip()
        for origin in os.environ.get("SEARCH_CORS_ORIGINS", "").split(",")
        if origin.strip()
    ]
    if "*" in configured_origins:
        raise ValueError("SEARCH_CORS_ORIGINS must list explicit origins; wildcard origins are not allowed.")
    if configured_origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=configured_origins,
            allow_credentials=False,
            allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
            allow_headers=["Content-Type"],
        )

    def refresh_search_index(app: FastAPI):
        canonical_chunks = load_corpus_chunks(corpus_path)
        stored_chunks = get_all_chunks(db_path)

        uploaded_chunks = []
        for chunk in stored_chunks:
            document_id = chunk["document_id"]
            uploaded_chunks.append({
                "chunk_id": f"uploaded_{document_id}_{chunk['chunk_id']}",
                "document_id": document_id,
                "document_name": chunk["document_name"],
                "language": chunk["language"],
                "text": chunk["normalized_text"],
                "original_text": chunk["original_text"],
                "chunk_index": chunk["chunk_index"],
                "source": chunk.get("source") or "uploaded",
                "source_url": None,
            })

        # A fresh index is built before swapping it in. With no stored
        # uploads, this receives exactly the canonical list and ordering.
        new_engine = BM25Search()
        new_engine.fit(canonical_chunks + uploaded_chunks)

        app.state.search_engine = new_engine
        app.state.canonical_chunks = canonical_chunks
        app.state.uploaded_chunks = uploaded_chunks
        app.state.index_loaded = True
        return new_engine

    @application.get("/")
    def home():
        return {
            "message": "Urdu-English Search Engine Backend is Running!",
            "status": "success",
        }

    @application.get("/health")
    def health_check():
        return {
            "status": "healthy" if getattr(application.state, "index_loaded", False) else "starting",
            "service": "search-engine-backend",
            "index_loaded": getattr(application.state, "index_loaded", False),
        }

    @application.get("/stats")
    def get_stats():
        canonical_chunks = getattr(application.state, "canonical_chunks", [])
        uploaded_chunks = getattr(application.state, "uploaded_chunks", [])
        counts = Counter()
        for chunk in canonical_chunks + uploaded_chunks:
            language = chunk["language"]
            if language in {"en", "english"}:
                counts["en"] += 1
            elif language in {"ur", "urdu"}:
                counts["ur"] += 1
            else:
                counts[language] += 1

        return {
            "total_chunks": len(canonical_chunks) + len(uploaded_chunks),
            "canonical_chunks": len(canonical_chunks),
            "uploaded_chunks": len(uploaded_chunks),
            "uploaded_documents": len({chunk["document_id"] for chunk in uploaded_chunks}),
            "total_searches": get_search_count(db_path),
            "languages": dict(counts),
            "retrieval_method": "BM25",
            "index_status": "ready" if getattr(application.state, "index_loaded", False) else "not_loaded",
        }

    @application.post("/search")
    def search(request: SearchRequest):
        query = request.query.strip()
        if not query:
            raise HTTPException(
                status_code=400,
                detail="Search query cannot be empty.",
            )

        if not getattr(application.state, "index_loaded", False):
            raise HTTPException(
                status_code=503,
                detail="Search index is not ready.",
            )

        try:
            results = application.state.search_engine.search(
                query=query,
                top_k=request.top_k,
            )
            save_search_history(query, len(results), detect_language(query), db_path)
            return {
                "query": query,
                "result_count": len(results),
                "retrieval_method": "BM25",
                "results": results,
            }
        except Exception as exc:
            logger.exception("Search request failed")
            raise HTTPException(
                status_code=500,
                detail="Search failed. Please try again.",
            ) from exc

    @application.get("/history")
    def recent_search_history(limit: int = 20):
        if limit < 1 or limit > 100:
            raise HTTPException(status_code=422, detail="Limit must be between 1 and 100.")
        return {
            "searches": get_recent_searches(limit, db_path),
            "total_searches": get_search_count(db_path),
        }

    @application.delete("/history")
    def clear_history():
        deleted = clear_search_history(db_path)
        return {"deleted": deleted, "total_searches": 0}

    @application.post("/upload")
    async def upload_document(file: UploadFile = File(...)):
        filename = _safe_filename(file.filename)
        extension = Path(filename).suffix.lower()
        if extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=415,
                detail="Supported file types are PDF, DOCX, and TXT.",
            )

        contents = await _read_upload_limited(file)
        _validate_upload_bytes(extension, contents)
        file_hash = hashlib.sha256(contents).hexdigest()

        existing = get_document_by_sha256(file_hash, db_path)
        if existing:
            raise HTTPException(
                status_code=409,
                detail=f"This file was already uploaded as {existing['document_name']}.",
            )

        try:
            with tempfile.TemporaryDirectory(prefix="urdu_search_upload_") as directory:
                temporary_path = Path(directory) / f"document{extension}"
                temporary_path.write_bytes(contents)
                processed = process_document(str(temporary_path))
        except OCRUnavailableError as exc:
            logger.info("OCR is unavailable for uploaded PDF: %s", exc)
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        except OCRProcessingError as exc:
            logger.info("OCR processing limit reached for uploaded PDF: %s", exc)
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        except Exception as exc:
            logger.exception("Document extraction failed for uploaded file")
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from this file. Check that it is a valid, text-based document.",
            ) from exc

        if not processed["chunks"]:
            raise HTTPException(
                status_code=400,
                detail="The document contains no searchable text.",
            )

        processed["document_name"] = filename
        for index, chunk in enumerate(processed["chunks"], start=1):
            chunk["chunk_id"] = f"{filename}_chunk_{index}"
            chunk["document_name"] = filename

        try:
            document_id = save_processed_document(
                processed,
                db_path,
                sha256=file_hash,
                source="uploaded",
            )
        except sqlite3.IntegrityError as exc:
            # The unique hash index closes the race between concurrent
            # duplicate checks and inserts.
            raise HTTPException(
                status_code=409,
                detail="This file has already been uploaded.",
            ) from exc

        refresh_search_index(application)

        return {
            "document_id": document_id,
            "document_name": filename,
            "language": processed["language"],
            "total_chunks": processed["total_chunks"],
            "size_bytes": len(contents),
            "source": "uploaded",
            "message": "Document uploaded and indexed successfully.",
        }

    return application


app = create_app()
