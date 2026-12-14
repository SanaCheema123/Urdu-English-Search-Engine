# Optional scanned-PDF OCR on Windows 11

The search engine uses Tesseract locally. It does not send uploaded PDFs or extracted text to a remote service. Text-based PDFs continue to use PyMuPDF text extraction. OCR runs only when a PDF page contains an image and has very little selectable text.

## Install Tesseract and English/Urdu models

1. Install the 64-bit Tesseract build linked from the [UB Mannheim Windows installer page](https://github.com/UB-Mannheim/tesseract/wiki). Keep its `tessdata` directory with the installation.
2. Make sure `eng.traineddata` and `urd.traineddata` exist in the installation's `tessdata` directory. The [Tesseract language data documentation](https://tesseract-ocr.github.io/tessdoc/Data-Files.html) recommends `tessdata_fast` for the speed/accuracy tradeoff. Download the `eng` and `urd` models from [tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast) if they were not selected in the installer.
3. Add the installation folder containing `tesseract.exe` to `PATH`, or configure the executable and model directory explicitly in PowerShell:

```powershell
$env:SEARCH_TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
$env:TESSDATA_PREFIX = 'C:\Program Files\Tesseract-OCR\tessdata'
$env:SEARCH_OCR_ENABLED = 'true'
$env:SEARCH_OCR_LANGUAGES = 'eng+urd'
```

These commands configure the current PowerShell session. Set them in the Windows user environment if they should persist, then restart the terminal and backend.

## Verify the local setup

```powershell
& $env:SEARCH_TESSERACT_CMD --version
& $env:SEARCH_TESSERACT_CMD --list-langs
```

The language list must include `eng` and `urd`. The API also checks the executable and requested models when it encounters scanned pages. OCR is disabled by default; when disabled, scanned PDFs receive an actionable upload error and the API remains available for ordinary searches and text-based PDFs.

## Limits

- PDFs are limited to 200 pages; at most 30 sparse image pages are OCR processed per upload.
- Pages are rendered one at a time in grayscale, capped at 12 million pixels, with a 20-second per-page and 180-second per-document OCR limit.
- The existing 10 MB upload limit and temporary-file cleanup still apply.
- OCR accuracy depends on scan quality, font, skew, and language model; verify extracted Urdu before relying on it.
