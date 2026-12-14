
from pathlib import Path

import pymupdf
from docx import Document

from backend.app.document_processing.ocr import (
    MAX_PDF_PAGES,
    OCRProcessingError,
    OCRUnavailableError,
    ocr_is_enabled,
    recognize_sparse_pages,
)


def extract_pdf(file_path: str) -> str:
    """Extract selectable text first; use local OCR only for text-poor PDFs."""
    with pymupdf.open(file_path) as pdf:
        if pdf.page_count > MAX_PDF_PAGES:
            raise OCRProcessingError(
                f"PDFs are limited to {MAX_PDF_PAGES} pages for safe local processing."
            )
        page_texts = [page.get_text() for page in pdf]
        sparse_image_pages = [
            index
            for index, page in enumerate(pdf)
            if sum(char.isalnum() for char in page_texts[index]) < 20 and page.get_images(full=True)
        ]
        # Image-backed pages with little selectable text are likely scans.
        # Ordinary text PDFs, including those with blank pages, retain their
        # original extraction behavior without requiring OCR installation.
        if sparse_image_pages:
            if not ocr_is_enabled():
                raise OCRUnavailableError(
                    "This PDF contains scanned pages with little selectable text. Enable local OCR by setting "
                    "SEARCH_OCR_ENABLED=true. Uploaded documents are processed locally."
                )
            page_texts = recognize_sparse_pages(pdf, page_texts, sparse_image_pages)
        return "\n".join(text for text in page_texts if text.strip())


def extract_docx(file_path: str) -> str:
    """Extract text from a Word document."""

    document = Document(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def extract_txt(file_path: str) -> str:
    """Extract text from a UTF-8 text file."""

    return Path(file_path).read_text(
        encoding="utf-8-sig"
    )


def extract_text(file_path: str) -> str:
    """
    Extract text from PDF, DOCX, or TXT files.

    Unsupported formats raise ValueError.
    Missing supported files raise FileNotFoundError.
    """

    path = Path(file_path)

    extension = path.suffix.lower()

    supported_formats = {".pdf", ".docx", ".txt"}

    # Step 1: Validate file extension
    if extension not in supported_formats:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    # Step 2: Validate file existence
    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    # Step 3: Extract document text
    if extension == ".pdf":
        return extract_pdf(str(path))

    elif extension == ".docx":
        return extract_docx(str(path))

    elif extension == ".txt":
        return extract_txt(str(path))
