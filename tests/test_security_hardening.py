from io import BytesIO
import asyncio
from pathlib import Path
import zipfile

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend.app.main import (
    _read_upload_limited,
    _safe_filename,
    _validate_upload_bytes,
    create_app,
)


class FakeUpload:
    def __init__(self, contents):
        self.contents = contents
        self.offset = 0
        self.read_sizes = []

    async def read(self, size):
        self.read_sizes.append(size)
        chunk = self.contents[self.offset:self.offset + size]
        self.offset += len(chunk)
        return chunk


def test_safe_filename_rejects_paths_controls_and_overlong_names():
    assert _safe_filename("notes.txt") == "notes.txt"
    for filename in ("../notes.txt", r"C:\private\notes.txt", "folder/name.txt", "bad\x00.txt", "x" * 241):
        with pytest.raises(HTTPException) as exc:
            _safe_filename(filename)
        assert exc.value.status_code == 400


@pytest.mark.parametrize("size,should_reject", [(10, False), (11, True)])
def test_upload_reader_enforces_limit_incrementally(monkeypatch, size, should_reject):
    import backend.app.main as main

    monkeypatch.setattr(main, "MAX_UPLOAD_SIZE", 10)
    monkeypatch.setattr(main, "MAX_UPLOAD_READ_CHUNK_SIZE", 4)
    upload = FakeUpload(b"x" * size)
    if should_reject:
        with pytest.raises(HTTPException) as exc:
            asyncio.run(_read_upload_limited(upload))
        assert exc.value.status_code == 413
    else:
        assert asyncio.run(_read_upload_limited(upload)) == b"x" * size
    assert all(request <= 4 for request in upload.read_sizes)
    assert upload.offset <= 11


def test_upload_validation_rejects_malformed_docx_and_non_utf8_txt():
    with pytest.raises(HTTPException) as docx_error:
        _validate_upload_bytes(".docx", b"PK not a zip archive")
    assert docx_error.value.status_code == 400

    with pytest.raises(HTTPException) as txt_error:
        _validate_upload_bytes(".txt", b"\xff\xfe\x00\x00")
    assert txt_error.value.status_code == 400
    assert "UTF-8" in txt_error.value.detail


def test_malformed_pdf_error_is_generic_and_temporary_file_is_cleaned(tmp_path, monkeypatch):
    db_path = tmp_path / "security.db"
    observed_paths = []

    def fail_extract(file_path):
        observed_paths.append(Path(file_path))
        assert observed_paths[-1].is_file()
        raise RuntimeError("sensitive parser path: C:/private/parser-state")

    monkeypatch.setattr("backend.app.main.process_document", fail_extract)
    with TestClient(create_app(db_path=db_path)) as client:
        response = client.post(
            "/upload",
            files={"file": ("malformed.pdf", b"%PDF-1.7 invalid body", "application/pdf")},
        )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Could not extract text from this file. Check that it is a valid, text-based document."
    )
    assert "sensitive parser path" not in response.text
    assert observed_paths
    assert not observed_paths[0].exists()


def test_search_errors_do_not_expose_internal_exception_details(tmp_path, monkeypatch):
    with TestClient(create_app(db_path=tmp_path / "search-error.db")) as client:
        def fail_search(**kwargs):
            raise RuntimeError("secret internal database path")

        monkeypatch.setattr(client.app.state.search_engine, "search", fail_search)
        response = client.post("/search", json={"query": "internet"})

    assert response.status_code == 500
    assert response.json()["detail"] == "Search failed. Please try again."
    assert "secret internal database path" not in response.text


def test_docx_archive_expansion_limit_is_checked_before_decompression(monkeypatch):
    import backend.app.main as main

    monkeypatch.setattr(main, "MAX_DOCX_EXPANDED_SIZE", 32)
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", "<Types/>" )
        archive.writestr("word/document.xml", "x" * 1000)

    with pytest.raises(HTTPException) as exc:
        _validate_upload_bytes(".docx", buffer.getvalue())
    assert exc.value.status_code == 400
    assert "safely" in exc.value.detail


def test_cors_requires_explicit_configured_origins(tmp_path, monkeypatch):
    monkeypatch.setenv("SEARCH_CORS_ORIGINS", "http://localhost:5173")
    with TestClient(create_app(db_path=tmp_path / "cors.db")) as client:
        allowed = client.options(
            "/search",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        denied = client.options(
            "/search",
            headers={
                "Origin": "http://attacker.invalid",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://localhost:5173"
    assert "access-control-allow-origin" not in denied.headers


def test_cors_rejects_wildcard_configuration(monkeypatch):
    monkeypatch.setenv("SEARCH_CORS_ORIGINS", "*")
    with pytest.raises(ValueError, match="wildcard origins are not allowed"):
        create_app()

