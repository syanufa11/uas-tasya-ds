---
name: pdf-processing
description: Use this skill whenever the user wants to read, extract text or tables, analyze, create, merge, split, rotate, watermark, extract images, inspect pages, or run OCR on PDF (.pdf) files.
license: Apache-2.0 (adapted from anthropics/skills/skills/pdf; see LICENSE.txt)
---

# PDF Processing Skill

Adapted from [`anthropics/skills/skills/pdf`](https://github.com/anthropics/skills/tree/main/skills/pdf) (Apache-2.0). See `REFERENCE.md` for advanced reference and `FORMS.md` for PDF form filling.

## When to Use This Skill

Use this skill whenever the user:
- References a `.pdf` file to read, summarize, or analyze.
- Needs to extract text, structured tables, metadata, or embedded images from a PDF.
- Needs to process scanned PDFs via OCR.
- Asks to create a new PDF document, or merge, split, rotate, watermark, or encrypt/decrypt PDF files.

## Supported File Formats

- **Input**: `.pdf` (text-based and scanned/image-based PDFs).
- **Output**: `.pdf`, `.txt`, `.csv`, `.xlsx`, `.png`/`.jpg` (extracted images or rendered pages).

## Required Dependencies

- **Python (recommended, lightweight)**:
  - `pdfplumber` — layout-aware text and table extraction.
  - `pymupdf` (`import pymupdf`) — fast text extraction, page rendering, image extraction, merging, splitting, and PDF creation.
  - `pypdf` — pure-Python merge, split, rotate, watermark, encrypt/decrypt.
  - `reportlab` — programmatic multi-page PDF creation (optional if using `pymupdf`).
- **OCR (for scanned PDFs)**:
  - `pytesseract` + `pdf2image` + Tesseract OCR binary + Poppler (`pdftoppm`).
- **Optional CLI tools**: `pdftotext` / `pdfimages` (Poppler), `qpdf`.

Install core Python libraries:
```bash
pip install pdfplumber pymupdf pypdf reportlab
```

## General Agent Rules

1. Inspect the input file (page count, metadata, text availability) before modifying anything.
2. Preserve original files unless explicitly instructed otherwise.
3. Never overwrite user files without permission; write outputs to a new filename.
4. Verify extracted content against the source document (check page count and sample text).
5. Preserve formatting and document structure whenever possible.
6. Do not fabricate missing content or data (if a page is scanned and OCR is unavailable, report it honestly).
7. Report processing errors and limitations honestly.
8. Verify generated PDF files can be opened and read back successfully.

## How to Read and Inspect PDFs

### Inspect Metadata & Extract Text (`pymupdf` or `pdfplumber`)
```python
import pymupdf

doc = pymupdf.open("input.pdf")
print("Pages:", len(doc))
print("Metadata:", doc.metadata)
for i, page in enumerate(doc):
    print(f"--- Page {i + 1} ---")
    print(page.get_text("text"))
doc.close()
```

### Extract Tables (`pdfplumber`)
```python
import pdfplumber

with pdfplumber.open("input.pdf") as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.extract_tables()
        for j, table in enumerate(tables):
            print(f"Page {i + 1}, Table {j + 1}:")
            for row in table:
                print(row)
```

### Extract Images (`pymupdf`)
```python
import pymupdf

doc = pymupdf.open("input.pdf")
for page_idx, page in enumerate(doc):
    for img_idx, img in enumerate(page.get_images(full=True)):
        xref = img[0]
        base = doc.extract_image(xref)
        with open(f"page{page_idx + 1}_img{img_idx + 1}.{base['ext']}", "wb") as f:
            f.write(base["image"])
doc.close()
```

### OCR on Scanned PDFs
```python
import pytesseract
from pdf2image import convert_from_path

images = convert_from_path("scanned.pdf")
for i, img in enumerate(images):
    print(f"=== Page {i + 1} ===")
    print(pytesseract.image_to_string(img))
```

## How to Create or Manipulate PDFs

### Create a PDF (`pymupdf`)
```python
import pymupdf

doc = pymupdf.open()
page = doc.new_page()
page.insert_text((72, 72), "Report Title", fontsize=18)
page.insert_text((72, 110), "Generated body text.", fontsize=11)
doc.save("output.pdf")
doc.close()
```

### Create a Structured Multi-Page PDF (`reportlab`)
```python
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

doc = SimpleDocTemplate("report.pdf", pagesize=letter)
styles = getSampleStyleSheet()
story = [
    Paragraph("Report Title", styles["Title"]),
    Spacer(1, 12),
    Paragraph("Body content goes here.", styles["Normal"]),
]
doc.build(story)
```
> **Note**: In ReportLab, avoid Unicode subscript/superscript characters (`₂`, `²`); use XML tags `<sub>2</sub>` and `<super>2</super>` inside `Paragraph`.

### Merge & Split PDFs (`pymupdf`)
```python
import pymupdf

# Merge
merged = pymupdf.open()
for path in ["doc1.pdf", "doc2.pdf"]:
    with pymupdf.open(path) as src:
        merged.insert_pdf(src)
merged.save("merged.pdf")
merged.close()

# Split (first 2 pages)
with pymupdf.open("input.pdf") as src:
    out = pymupdf.open()
    out.insert_pdf(src, from_page=0, to_page=1)
    out.save("pages_1_2.pdf")
    out.close()
```

## How to Verify Generated Output

1. Reopen the generated `.pdf` with `pymupdf` or `pdfplumber`.
2. Confirm `len(doc) > 0` and extracted text matches expected content.
3. For visual verification, render pages to PNG (`page.get_pixmap(dpi=150).save("page1.png")`) and inspect layout.

## Limitations & Unsupported Operations

- Scanned/image-only PDFs return empty text with standard extractors and require Tesseract OCR (`pytesseract` + `pdf2image` + Poppler).
- Complex borderless or multi-level merged tables may require custom `pdfplumber` `table_settings`.
- Password-protected PDFs require the correct password to decrypt.
- Direct in-place text reflow editing of arbitrary existing PDFs is unreliable; prefer regenerating from source (DOCX/HTML/Markdown) when heavy layout edits are needed.

## Error Handling & Fallbacks

- **Empty text extracted**: Check if the PDF is scanned (`len(page.get_images()) > 0`); fall back to OCR if Tesseract is available, otherwise inform the user that OCR dependencies are required.
- **`pypdf` or `reportlab` not installed**: Fall back to `pymupdf` for reading, merging, splitting, and basic PDF creation.
- **Corrupted or encrypted PDF**: Catch exceptions explicitly, report the exact error, and do not fabricate content.
