"""Optional, local Tesseract OCR helpers for scanned PDF pages."""

import os
import re
import shutil
import subprocess
import time

import pymupdf


OCR_ENABLED_ENV = "SEARCH_OCR_ENABLED"
TESSERACT_CMD_ENV = "SEARCH_TESSERACT_CMD"
OCR_LANGUAGES_ENV = "SEARCH_OCR_LANGUAGES"
MAX_PDF_PAGES = 200
MAX_OCR_PAGES = 30
MAX_OCR_TOTAL_SECONDS = 180
OCR_PAGE_TIMEOUT_SECONDS = 20
OCR_RENDER_DPI = 180
OCR_MAX_PIXELS = 12_000_000


class OCRUnavailableError(RuntimeError):
    """OCR was requested but its local configuration is incomplete."""


class OCRProcessingError(RuntimeError):
    """A page could not be OCR processed within configured safety limits."""


def ocr_is_enabled() -> bool:
    return os.environ.get(OCR_ENABLED_ENV, "false").strip().lower() in {"1", "true", "yes", "on"}


def get_tesseract_command() -> str | None:
    configured = os.environ.get(TESSERACT_CMD_ENV, "").strip().strip('"')
    if configured:
        if os.path.isfile(configured):
            return configured
        return shutil.which(configured)
    return shutil.which("tesseract")


def get_available_languages(command: str | None = None) -> set[str]:
    executable = command or get_tesseract_command()
    if not executable:
        raise OCRUnavailableError(
            "Scanned PDF detected, but Tesseract OCR was not found. Install Tesseract and add it to PATH, "
            "or set SEARCH_TESSERACT_CMD to tesseract.exe."
        )
    try:
        result = subprocess.run(
            [executable, "--list-langs"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise OCRUnavailableError(
            "Tesseract OCR could not be started. Check SEARCH_TESSERACT_CMD and the local installation."
        ) from exc
    if result.returncode != 0:
        raise OCRUnavailableError(
            "Tesseract OCR could not list its language data. Check the Tesseract installation and TESSDATA_PREFIX."
        )
    languages = set()
    for line in (result.stdout + "\n" + result.stderr).splitlines():
        language = line.strip()
        if language and not language.lower().startswith("list of available"):
            languages.add(language)
    return languages


def configured_languages() -> tuple[str, ...]:
    raw = os.environ.get(OCR_LANGUAGES_ENV, "eng+urd").strip()
    languages = tuple(part for part in re.split(r"[+,\s]+", raw) if part)
    if not languages or any(not re.fullmatch(r"[a-z0-9_]+", language) for language in languages):
        raise OCRUnavailableError(
            "SEARCH_OCR_LANGUAGES must be a '+'-separated list of Tesseract language codes, such as eng+urd."
        )
    return languages


def _render_page_for_ocr(page: pymupdf.Page) -> bytes:
    rect = page.rect
    dpi = OCR_RENDER_DPI
    estimated_pixels = max(1, rect.width * rect.height * (dpi / 72) ** 2)
    if estimated_pixels > OCR_MAX_PIXELS:
        maximum_safe_dpi = (OCR_MAX_PIXELS / max(1, rect.width * rect.height)) ** 0.5 * 72
        if maximum_safe_dpi < 72:
            raise OCRProcessingError("A scanned PDF page is too large to render safely for OCR.")
        dpi = min(dpi, int(maximum_safe_dpi))
    pixmap = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY, alpha=False)
    try:
        if pixmap.width * pixmap.height > OCR_MAX_PIXELS:
            raise OCRProcessingError("A scanned PDF page is too large to render safely for OCR.")
        return pixmap.tobytes("png")
    finally:
        del pixmap


def recognize_page(page: pymupdf.Page, command: str, languages: tuple[str, ...], timeout: float) -> str:
    image_bytes = _render_page_for_ocr(page)
    try:
        result = subprocess.run(
            [command, "stdin", "stdout", "--psm", "3", "-l", "+".join(languages)],
            input=image_bytes,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise OCRProcessingError("OCR exceeded its per-page processing time limit.") from exc
    except OSError as exc:
        raise OCRUnavailableError(
            "Tesseract OCR could not be started. Check SEARCH_TESSERACT_CMD and the local installation."
        ) from exc
    if result.returncode != 0:
        raise OCRProcessingError("Tesseract could not recognize text on a PDF page. Check its language data and installation.")
    return result.stdout.decode("utf-8", errors="replace").strip()


def recognize_sparse_pages(
    document: pymupdf.Document,
    page_texts: list[str],
    page_indices: list[int] | None = None,
) -> list[str]:
    """OCR text-poor pages in order, using bounded, per-page rendering."""
    sparse_pages = page_indices if page_indices is not None else [
        index for index, text in enumerate(page_texts) if sum(char.isalnum() for char in text) < 20
    ]
    if not sparse_pages:
        return page_texts
    if not ocr_is_enabled():
        raise OCRUnavailableError(
            "This PDF has little selectable text and appears to be scanned. Enable local OCR by setting "
            "SEARCH_OCR_ENABLED=true. Uploaded documents are processed locally."
        )

    command = get_tesseract_command()
    available = get_available_languages(command)
    languages = configured_languages()
    missing = [language for language in languages if language not in available]
    if missing:
        missing_list = ", ".join(missing)
        raise OCRUnavailableError(
            f"Tesseract is missing required OCR language data: {missing_list}. Install the matching .traineddata "
            "files (English: eng, Urdu: urd) and configure TESSDATA_PREFIX if needed."
        )

    if len(sparse_pages) > MAX_OCR_PAGES:
        raise OCRProcessingError(
            f"This PDF has {len(sparse_pages)} pages requiring OCR; the current limit is {MAX_OCR_PAGES} pages per document."
        )

    output = list(page_texts)
    deadline = time.monotonic() + MAX_OCR_TOTAL_SECONDS
    for index in sparse_pages:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise OCRProcessingError("OCR exceeded the document processing time limit.")
        output[index] = recognize_page(
            document[index], command, languages, min(OCR_PAGE_TIMEOUT_SECONDS, remaining)
        )
    return output
