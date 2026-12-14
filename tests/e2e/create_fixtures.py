import sys
from pathlib import Path

import pymupdf
from docx import Document


output = Path(sys.argv[1])
output.mkdir(parents=True, exist_ok=True)

(output / "playwright-upload.txt").write_text(
    "Playwright isolated text document with unique sapphiretxtmarker search term. "
    "\u06cc\u06c1 \u0627\u0631\u062f\u0648 \u0645\u062e\u062a\u0644\u0637 \u0645\u062a\u0646 \u06c1\u06d2\u06d4",
    encoding="utf-8",
)

docx = Document()
docx.add_heading("Playwright isolated DOCX", level=1)
docx.add_paragraph("Unique docxmarker search term for browser upload coverage.")
docx.save(output / "playwright-upload.docx")

pdf = pymupdf.open()
page = pdf.new_page()
page.insert_text((72, 72), "Unique pdfmarker search term for Playwright browser upload coverage.")
pdf.save(output / "playwright-upload.pdf")
pdf.close()
