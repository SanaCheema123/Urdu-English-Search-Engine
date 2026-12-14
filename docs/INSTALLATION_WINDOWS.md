# Installation and release checks (Windows 11)

This guide targets the application in this repository. The current tested toolchain is Python 3.11.9, Node.js 26.14.0, npm 11.21.3, and Tesseract 5.5.3. Python packages and frontend packages are pinned to the versions tested for this release audit. Use 64-bit Python and Tesseract.

## Prerequisites

- Windows 11 x64.
- Python 3.11 (3.11.9 was tested). Ensure `python` in PowerShell resolves to Python 3.11; check with `python --version`.
- Node.js 22.12 or later and npm 10 or later. Node.js 26.14.0 and npm 11.21.3 were tested.
- Git is optional for a source archive; use it to clone the project if needed.
- Tesseract OCR is optional unless scanned PDF OCR is needed. The verified Windows installation was Tesseract 5.5.3 with `eng` and `urd` language data.

## Install

Run these commands from the project root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements-dev.txt
cd frontend
npm ci
cd ..
```

The runtime dependency list is in `backend/requirements.txt`. `backend/requirements-dev.txt` adds httpx2 and pytest for tests. The optional `backend/requirements-evaluation.txt` contains NumPy, pandas, and requests used by offline corpus review/collection utilities; these are not needed to run the app or its tests. The previous unpinned manifest also listed unused neural retrieval, vector database, and ORM packages; they are intentionally not part of the app installation.

Direct Python runtime dependencies: FastAPI 0.165.0, Pydantic 2.14.4, PyMuPDF 2.2, python-docx 1.2.0, python-multipart 0.0.34, rank-bm25 0.2.2, and uvicorn[standard] 0.55.0. Direct test dependencies: httpx2 2.17.0 and pytest 9.2.0. Direct frontend runtime dependencies are React 19.3.1, React DOM 19.3.1, and lucide-react 1.89.0. Vite 8.4.2, `@vitejs/plugin-react` 6.3.1, and `@playwright/test` 1.65.2 are development/build/test dependencies.

## Tesseract OCR (optional)

Install the 64-bit Tesseract Windows build and ensure its `tessdata` directory contains `eng.traineddata` and `urd.traineddata`. The configured command can be verified with:

```powershell
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --version
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --list-langs
```

The second command must list both `eng` and `urd`. For the current PowerShell session, configure OCR with:

```powershell
$env:SEARCH_OCR_ENABLED = 'true'
$env:SEARCH_TESSERACT_CMD = 'C:\Program Files\Tesseract-OCR\tesseract.exe'
$env:SEARCH_OCR_LANGUAGES = 'eng+urd'
# Optional when Tesseract does not find its models automatically:
$env:TESSDATA_PREFIX = 'C:\Program Files\Tesseract-OCR\tessdata'
```

OCR is disabled by default. When enabled, it runs locally only for image-backed PDF pages with little selectable text. Ordinary text PDFs continue through PyMuPDF text extraction and do not require Tesseract.

## Start the app

Open two PowerShell terminals at the project root. In the first, activate the virtual environment and start the API:

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

In the second terminal, start the frontend:

```powershell
cd frontend
npm run dev
```

Open <http://127.0.0.1:5173>. Vite proxies `/api` to `http://127.0.0.1:8000`. The default SQLite database is `backend/data/search_engine.db`; uploads and successful search history are persisted there.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `SEARCH_OCR_ENABLED` | `false` | Enables local OCR for sparse image-backed PDF pages. |
| `SEARCH_TESSERACT_CMD` | Search `PATH` for `tesseract` | Explicit path to `tesseract.exe`. |
| `SEARCH_OCR_LANGUAGES` | `eng+urd` | Plus/comma/space separated Tesseract model codes. Every configured model must be installed. |
| `TESSDATA_PREFIX` | Tesseract's install default | Optional model directory override. |
| `SEARCH_CORS_ORIGINS` | unset/empty | Optional comma-separated explicit browser origins. Wildcards are rejected. Vite's local proxy normally avoids direct cross-origin requests. |
| `SEARCH_API_PROXY_TARGET` | `http://127.0.0.1:8000` | Backend destination for the Vite `/api` proxy. |

OCR safety limits are 200 PDF pages, 30 OCR pages per document, 12 million rendered pixels per page, 20 seconds per page, 180 seconds per document, and 10 MB per upload.

## Tests and release checks

From the project root, with `.venv` active:

```powershell
python -m pytest -q
```

Build the production frontend and run the browser E2E suite:

```powershell
cd frontend
npm run build
npm run test:e2e
```

`npm ci` installs exactly from `frontend/package-lock.json`. The E2E runner starts an isolated temporary SQLite database and removes its temporary upload fixtures after the run. It launches its backend with the project `.venv`, so retain that environment at the documented path for the E2E command.

The full test suite includes real Tesseract integration tests when the executable and required language data are discoverable. Configure `SEARCH_TESSERACT_CMD` before running tests if Tesseract is not on `PATH`.

## Known limitations and release status

- Urdu OCR remains partial. On the checked-in readable Urdu scan, the tested Tesseract 5.5.3 setup reliably recognized `یہ اردو` but misrecognized the rest of the line. PSM, 300 DPI, cropping, thresholding, scaling, and deskew experiments did not produce a reliable overall improvement. Review Urdu OCR text before relying on it; recognition quality depends on the document and model.
- OCR runs only on pages that contain an image and fewer than 20 selectable alphanumeric characters. It does not merge existing selectable text with OCR output for the same page.
- There is no authentication or multi-user isolation; the app is intended for local use.
- Uploaded files are limited to 10 MB. OCR limits can reject large or time-consuming scans.

The dependency manifests and installation path were tested as described in the release audit. A clean installation is established only when the isolated installation command and checks complete successfully on the target machine.
