
from pathlib import Path

from docx import Document
import pymupdf

from backend.app.document_processing.extractor import extract_text


UPLOAD_DIR = Path("backend/data/uploads")


def test_txt_extraction():
    text = extract_text(str(UPLOAD_DIR / "sample_bilingual.txt"))

    assert "English paragraph" in text
    assert "یہ اردو میں" in text


def test_docx_extraction():
    text = extract_text(str(UPLOAD_DIR / "sample_bilingual.docx"))

    assert "English paragraph" in text
    assert "یہ اردو کا" in text


def test_pdf_extraction():
    text = extract_text(str(UPLOAD_DIR / "sample_english.pdf"))

    assert "English PDF extraction test" in text


def test_unsupported_file():
    try:
        extract_text(str(UPLOAD_DIR / "sample.xyz"))
    except ValueError as error:
        assert "Unsupported file format" in str(error)
    else:
        assert False, "Expected ValueError was not raised"
