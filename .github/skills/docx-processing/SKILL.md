---
name: docx-processing
description: Use this skill whenever the user wants to read, analyze, create, edit, or format Word documents (.docx, .dotx), including paragraphs, headings, tables, images, headers, footers, page numbers, academic reports, and formal proposals.
license: Apache-2.0 (adapted from anthropics/skills/skills/docx; see LICENSE.txt)
---

# DOCX Processing Skill

Adapted from [`anthropics/skills/skills/docx`](https://github.com/anthropics/skills/tree/main/skills/docx) (Apache-2.0).

## When to Use This Skill

Use this skill whenever the user:
- References a `.docx` or `.dotx` file to read, summarize, or inspect.
- Needs to extract paragraphs, headings, tables, headers/footers, or embedded images.
- Asks to create or edit formal documents, academic reports, proposals, or memos in Word format.
- Needs to preserve existing Word document structure, styles, or formatting during edits.

## Supported File Formats

- **Input**: `.docx`, `.dotx` (legacy `.doc` requires conversion via LibreOffice `soffice --headless --convert-to docx`).
- **Output**: `.docx`, `.md`/`.txt` (extracted text), `.pdf` (if LibreOffice is available).

## Required Dependencies

- **Python (primary, cross-platform)**:
  - `python-docx` (`pip install python-docx`) — read, create, and edit `.docx` files.
- **Node.js (optional, for advanced creation from scratch)**:
  - `docx` npm package (`npm install docx`).
- **Optional CLI tools**: `pandoc` (Markdown extraction), LibreOffice `soffice` + `pdftoppm` (visual QA rendering).

## General Agent Rules

1. Inspect the input `.docx` (paragraphs, styles, tables, sections) before modifying anything.
2. Preserve original files unless explicitly instructed otherwise.
3. Never overwrite user files without permission; save modified documents to a new path.
4. Verify extracted content against the source document (check paragraph/table counts).
5. Preserve formatting and document structure whenever possible (modify `run.text` rather than overwriting `paragraph.text` when keeping inline styles).
6. Do not fabricate missing content or data.
7. Report processing errors and limitations honestly.
8. Verify generated `.docx` files can be reopened and read back without errors.

## How to Read and Inspect DOCX Files

### Inspect Structure, Headings, Paragraphs, and Tables (`python-docx`)
```python
from docx import Document

doc = Document("input.docx")
print(
    f"Paragraphs: {len(doc.paragraphs)}, Tables: {len(doc.tables)}, Sections: {len(doc.sections)}"
)

for p in doc.paragraphs:
    if p.text.strip():
        print(f"[{p.style.name}] {p.text}")

for t_idx, table in enumerate(doc.tables):
    print(f"--- Table {t_idx + 1} ({len(table.rows)}x{len(table.columns)}) ---")
    for row in table.rows:
        print([cell.text.strip() for cell in row.cells])
```

### Extract Embedded Images (`zipfile`)
```python
import zipfile, os

with zipfile.ZipFile("input.docx", "r") as z:
    for name in z.namelist():
        if name.startswith("word/media/"):
            out_name = os.path.basename(name)
            with open(out_name, "wb") as f:
                f.write(z.read(name))
```

## How to Create or Edit DOCX Files

### Create a Structured Formal Document (`python-docx`)
```python
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

doc = Document()

# Header & Footer with Page Number
section = doc.sections[0]
section.header.paragraphs[0].text = "Academic Report Header"
footer_p = section.footer.paragraphs[0]
footer_p.text = "Page "
run = footer_p.add_run()
fldChar1 = OxmlElement("w:fldChar")
fldChar1.set(qn("w:fldCharType"), "begin")
instrText = OxmlElement("w:instrText")
instrText.text = "PAGE"
fldChar2 = OxmlElement("w:fldChar")
fldChar2.set(qn("w:fldCharType"), "end")
run._r.append(fldChar1)
run._r.append(instrText)
run._r.append(fldChar2)

# Headings and Body
doc.add_heading("Document Title", level=0)
doc.add_heading("1. Introduction", level=1)
doc.add_paragraph("Formal introductory paragraph.")

# Table
table = doc.add_table(rows=2, cols=2)
table.style = "Table Grid"
table.cell(0, 0).text = "Metric"
table.cell(0, 1).text = "Value"
table.cell(1, 0).text = "Accuracy"
table.cell(1, 1).text = "95.2%"

doc.save("output.docx")
```

### Edit Existing DOCX While Preserving Formatting
- Replace text at the `run` level (`run.text = ...`) to preserve bold/italic/font styling.
- For complex tracked changes (redlining) or comments, unpack the `.docx` ZIP archive, edit `word/document.xml` carefully without reformatting XML, and re-zip.

### Creating with `docx` (Node.js) — Key Gotchas (from upstream)
- Page size defaults to A4; set explicit DXA dimensions (`1440 DXA = 1 inch`) for US Letter.
- Set both `columnWidths` on tables and `width` on every cell in `WidthType.DXA`.
- Use `ShadingType.CLEAR`, never `ShadingType.SOLID`.
- Place `PageBreak` inside a `Paragraph`, and use separate `Paragraph` elements instead of `\n`.

## How to Verify Generated Output

1. Reopen the generated `.docx` using `Document("output.docx")` and verify paragraph count, heading styles, table contents, and header/footer text.
2. Optionally convert to PDF via LibreOffice (`soffice --headless --convert-to pdf output.docx`) and inspect rendered pages visually.

## Limitations & Unsupported Operations

- Legacy binary `.doc` files cannot be read directly by `python-docx`; convert to `.docx` via LibreOffice first.
- `python-docx` has limited native support for tracked changes (`<w:ins>`/`<w:del>`), comments, and SmartArt; those require direct OOXML manipulation.
- Automatic Table of Contents (TOC) page numbers require Word or LibreOffice to update fields upon opening.

## Error Handling & Fallbacks

- **`PackageNotFoundError` / `BadZipFile`**: The file is corrupted, password-protected, or a legacy `.doc` file renamed to `.docx`. Report the exact error to the user.
- **Missing `pandoc` or LibreOffice**: Use `python-docx` for all text/table extraction and creation, and note that visual PDF rendering was skipped.
