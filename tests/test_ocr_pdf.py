import shutil
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient

from backend.app.document_processing import extractor, ocr
from backend.app.document_processing.extractor import extract_pdf
from backend.app.document_processing.ocr import OCRProcessingError, OCRUnavailableError
from backend.app.document_processing.storage import get_document_chunks
from backend.app.main import create_app


def make_scanned_pdf(text_pages):
    output = pymupdf.open()
    for text in text_pages:
        source = pymupdf.open()
        page = source.new_page(width=612, height=792)
        page.insert_text((60, 120), text, fontsize=24)
        pixmap = page.get_pixmap(dpi=180, colorspace=pymupdf.csGRAY, alpha=False)
        image = pixmap.tobytes("png")
        output_page = output.new_page(width=612, height=792)
        output_page.insert_image(output_page.rect, stream=image)
        source.close()
        del pixmap
    data = output.tobytes()
    output.close()
    return data


def write_scanned_pdf(path, text_pages):
    path.write_bytes(make_scanned_pdf(text_pages))
    return path


def test_text_pdf_keeps_existing_extraction_without_ocr(tmp_path, monkeypatch):
    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "English PDF extraction test", fontsize=12)
    path = tmp_path / "digital.pdf"
    pdf.save(path)
    pdf.close()
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setattr(extractor, "recognize_sparse_pages", lambda *args, **kwargs: pytest.fail("OCR ran for a text PDF"))

    text = extract_pdf(str(path))

    assert "English PDF extraction test" in text


def test_scanned_pdf_reports_ocr_disabled_clearly(tmp_path, monkeypatch):
    path = write_scanned_pdf(tmp_path / "scan.pdf", ["Scanned English page 1"])
    monkeypatch.delenv("SEARCH_OCR_ENABLED", raising=False)

    with pytest.raises(OCRUnavailableError, match="SEARCH_OCR_ENABLED=true"):
        extract_pdf(str(path))


def test_missing_tesseract_reports_configuration_error(tmp_path, monkeypatch):
    path = write_scanned_pdf(tmp_path / "scan.pdf", ["Scanned English page 2"])
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.delenv("SEARCH_TESSERACT_CMD", raising=False)
    monkeypatch.setattr(shutil, "which", lambda _: None)

    with pytest.raises(OCRUnavailableError, match="Tesseract OCR was not found"):
        extract_pdf(str(path))


def test_missing_language_pack_reports_required_language(tmp_path, monkeypatch):
    path = write_scanned_pdf(tmp_path / "scan.pdf", ["Scanned English page 3"])
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.delenv("SEARCH_OCR_LANGUAGES", raising=False)
    monkeypatch.setattr(ocr, "get_tesseract_command", lambda: "tesseract-test-double")
    monkeypatch.setattr(ocr, "get_available_languages", lambda _: {"eng"})

    with pytest.raises(OCRUnavailableError, match="urd"):
        extract_pdf(str(path))


def test_scanned_pdf_upload_returns_actionable_missing_tesseract_error(tmp_path, monkeypatch):
    pdf = make_scanned_pdf(["Scanned page for API error handling"])
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.delenv("SEARCH_TESSERACT_CMD", raising=False)
    monkeypatch.setattr(shutil, "which", lambda _: None)

    with TestClient(create_app(db_path=tmp_path / "missing-ocr.db")) as client:
        response = client.post("/upload", files={"file": ("scanned.pdf", pdf, "application/pdf")})

    assert response.status_code == 503
    assert "Tesseract OCR was not found" in response.json()["detail"]


def test_ocr_page_count_and_document_page_count_limits(tmp_path, monkeypatch):
    path = write_scanned_pdf(tmp_path / "multi-scan.pdf", ["Scan page one", "Scan page two"])
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setattr(ocr, "get_tesseract_command", lambda: "tesseract-test-double")
    monkeypatch.setattr(ocr, "get_available_languages", lambda _: {"eng", "urd"})
    monkeypatch.setattr(ocr, "MAX_OCR_PAGES", 1)

    with pytest.raises(OCRProcessingError, match="limit is 1 pages"):
        extract_pdf(str(path))
    monkeypatch.setattr(extractor, "MAX_PDF_PAGES", 1)
    with pytest.raises(OCRProcessingError, match="limited to 1 pages"):
        extract_pdf(str(path))


def test_page_rendering_rejects_pixels_over_safe_limit(monkeypatch):
    pdf = pymupdf.open()
    page = pdf.new_page(width=612, height=792)
    monkeypatch.setattr(ocr, "OCR_MAX_PIXELS", 1000)
    try:
        with pytest.raises(OCRProcessingError, match="too large to render safely"):
            ocr._render_page_for_ocr(page)
    finally:
        pdf.close()


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("eng", "Scanned English OCR reads this page clearly"),
        ("urd", "یہ اردو OCR کا ٹیسٹ ہے"),
    ],
)
def test_real_scanned_pdf_ocr(language, text, tmp_path, monkeypatch):
    try:
        command = ocr.get_tesseract_command()
        available = ocr.get_available_languages(command)
    except OCRUnavailableError:
        pytest.skip("Local Tesseract and OCR language data are not installed")
    if not command or language not in available:
        pytest.skip(f"Local Tesseract {language} language data is not installed")

    if language == "urd":
        path = Path(__file__).parent / "fixtures" / "scanned_urdu.pdf"
    else:
        path = write_scanned_pdf(tmp_path / f"real-{language}.pdf", [text])
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setenv("SEARCH_OCR_LANGUAGES", language)

    recognized = extract_pdf(str(path))
    if language == "eng":
        assert "Scanned" in recognized and "English" in recognized
    else:
        assert "اردو" in recognized


@pytest.mark.parametrize(
    ("language", "query"),
    [("eng", "copper lighthouse"), ("urd", "اردو")],
)
def test_real_ocr_upload_is_searchable_after_restart(language, query, tmp_path, monkeypatch):
    try:
        command = ocr.get_tesseract_command()
        available = ocr.get_available_languages(command)
    except OCRUnavailableError:
        pytest.skip("Local Tesseract and OCR language data are not installed")
    if not command or language not in available:
        pytest.skip(f"Local Tesseract {language} language data is not installed")

    if language == "urd":
        path = Path(__file__).parent / "fixtures" / "scanned_urdu.pdf"
        pdf_bytes = path.read_bytes()
        filename = "real-urdu-scan.pdf"
    else:
        pdf_bytes = make_scanned_pdf(["Tesseract OCR persistence marker copper lighthouse 3194"])
        filename = "real-english-scan.pdf"

    db_path = tmp_path / f"real-{language}-ocr.db"
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setenv("SEARCH_OCR_LANGUAGES", language)
    with TestClient(create_app(db_path=db_path)) as client:
        upload = client.post("/upload", files={"file": (filename, pdf_bytes, "application/pdf")})
        assert upload.status_code == 200, upload.text
        document_id = upload.json()["document_id"]
        before_restart = client.post("/search", json={"query": query, "top_k": 20})
        assert any(result["document_id"] == document_id for result in before_restart.json()["results"])

    with TestClient(create_app(db_path=db_path)) as restarted:
        after_restart = restarted.post("/search", json={"query": query, "top_k": 20})
    assert any(result["document_id"] == document_id for result in after_restart.json()["results"])


def test_real_urdu_scan_phrase_is_persisted_and_searchable_after_restart(tmp_path, monkeypatch):
    """Exercise the real Urdu model against the readable, image-only fixture."""
    try:
        command = ocr.get_tesseract_command()
        available = ocr.get_available_languages(command)
    except OCRUnavailableError:
        pytest.skip("Local Tesseract and Urdu language data are not installed")
    if not command or not {"eng", "urd"}.issubset(available):
        pytest.skip("Local Tesseract eng and urd language data are not installed")

    path = Path(__file__).parent / "fixtures" / "scanned_urdu.pdf"
    db_path = tmp_path / "real-urdu-ocr.db"
    # This is the first Urdu phrase consistently recognized in real OCR runs.
    expected_phrase = "\u06cc\u06c1 \u0627\u0631\u062f\u0648"
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setenv("SEARCH_OCR_LANGUAGES", "eng+urd")

    with TestClient(create_app(db_path=db_path)) as client:
        upload = client.post(
            "/upload",
            files={"file": ("readable-urdu-scan.pdf", path.read_bytes(), "application/pdf")},
        )
        assert upload.status_code == 200, upload.text
        document_id = upload.json()["document_id"]

        saved_chunks = get_document_chunks(document_id, db_path)
        assert saved_chunks
        assert expected_phrase in saved_chunks[0]["original_text"]

        before_restart = client.post(
            "/search",
            json={"query": expected_phrase, "top_k": 20},
        )
        assert any(result["document_id"] == document_id for result in before_restart.json()["results"])

    with TestClient(create_app(db_path=db_path)) as restarted:
        after_restart = restarted.post(
            "/search",
            json={"query": expected_phrase, "top_k": 20},
        )
    assert any(result["document_id"] == document_id for result in after_restart.json()["results"])


def test_ocr_chunks_persist_and_search_after_restart(tmp_path, monkeypatch):
    pdf = make_scanned_pdf(["image-only placeholder page"])
    db_path = tmp_path / "ocr-persistence.db"
    marker = "ocrpersistmarker"
    monkeypatch.setenv("SEARCH_OCR_ENABLED", "true")
    monkeypatch.setenv("SEARCH_OCR_LANGUAGES", "eng+urd")
    monkeypatch.setattr(ocr, "get_tesseract_command", lambda: "tesseract-test-double")
    monkeypatch.setattr(ocr, "get_available_languages", lambda _: {"eng", "urd"})
    monkeypatch.setattr(ocr, "recognize_page", lambda *args, **kwargs: f"recognized local OCR {marker} searchable text")

    with TestClient(create_app(db_path=db_path)) as client:
        uploaded = client.post("/upload", files={"file": ("scanned-note.pdf", pdf, "application/pdf")})
        assert uploaded.status_code == 200, uploaded.text
        document_id = uploaded.json()["document_id"]
        before_restart = client.post("/search", json={"query": marker, "top_k": 10})
        assert any(result["document_id"] == document_id for result in before_restart.json()["results"])

    with TestClient(create_app(db_path=db_path)) as restarted_client:
        after_restart = restarted_client.post("/search", json={"query": marker, "top_k": 10})

    assert any(result["document_id"] == document_id for result in after_restart.json()["results"])
    saved_chunks = get_document_chunks(document_id, db_path)
    assert marker in saved_chunks[0]["original_text"]


def test_malformed_and_oversized_pdf_uploads_are_rejected(tmp_path, monkeypatch):
    db_path = tmp_path / "pdf-limits.db"
    monkeypatch.setattr("backend.app.main.MAX_UPLOAD_SIZE", 16)
    with TestClient(create_app(db_path=db_path)) as client:
        oversized = client.post(
            "/upload",
            files={"file": ("oversized.pdf", b"%PDF-" + b"x" * 20, "application/pdf")},
        )
        malformed = client.post(
            "/upload",
            files={"file": ("malformed.pdf", b"%PDF-1.7 broken", "application/pdf")},
        )
    assert oversized.status_code == 413
    assert malformed.status_code == 400

