
from pathlib import Path
import pymupdf
from docx import Document

output = Path("backend/data/uploads")
output.mkdir(parents=True, exist_ok=True)

# Create bilingual DOCX
doc = Document()
doc.add_heading("Bilingual Test Document", level=1)
doc.add_paragraph("This is an English paragraph.")
doc.add_paragraph("یہ اردو کا ایک نمونہ پیراگراف ہے۔")
doc.save(output / "sample_bilingual.docx")

# Create English PDF
pdf = pymupdf.open()
page = pdf.new_page()
page.insert_text(
    (72, 72),
    "This is an English PDF extraction test.",
    fontsize=12
)
pdf.save(output / "sample_english.pdf")
pdf.close()

print("Sample DOCX and PDF created successfully.")
