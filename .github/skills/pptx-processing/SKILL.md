---
name: pptx-processing
description: Use this skill whenever the user wants to read, analyze, extract text/tables/notes/images from, create, or edit PowerPoint presentations (.pptx, .potx), including layouts, themes, charts, and professional academic or business slide decks.
license: Apache-2.0 (adapted from anthropics/skills/skills/pptx; see LICENSE.txt)
---

# PowerPoint (PPT/PPTX) Processing Skill

Adapted from [`anthropics/skills/skills/pptx`](https://github.com/anthropics/skills/tree/main/skills/pptx) (Apache-2.0).

## When to Use This Skill

Use this skill whenever the user:
- References a `.pptx` or `.potx` file to read, summarize, or extract slide text, tables, images, or speaker notes.
- Asks to create a new academic or business PowerPoint presentation with structured layouts, themes, or native charts.
- Needs to edit or update an existing presentation while preserving its layout and formatting.

## Supported File Formats

- **Input**: `.pptx`, `.potx` (legacy `.ppt` requires conversion via LibreOffice `soffice --headless --convert-to pptx`).
- **Output**: `.pptx`, `.potx`, `.md`/`.txt` (extracted slide content), `.pdf`/`.png` (if LibreOffice + Poppler are available).

## Required Dependencies

- **Python (primary, cross-platform)**:
  - `python-pptx` (`pip install python-pptx`) — read, create, and edit `.pptx` presentations, tables, native charts, and speaker notes.
- **Node.js (optional, for rich styled deck generation)**:
  - `pptxgenjs` (`npm install pptxgenjs`).
- **Optional CLI tools**: LibreOffice `soffice` + `pdftoppm` (visual QA slide rendering).

## General Agent Rules

1. Inspect the input presentation (slide count, layouts, text, tables, notes) before modifying anything.
2. Preserve original files unless explicitly instructed otherwise.
3. Never overwrite user files without permission; save modified decks to a new filename.
4. Verify extracted slide text, tables, and notes against the source deck.
5. Preserve existing presentation formatting and layouts whenever possible (update `run.text` instead of replacing `text_frame.text` to keep run-level styling).
6. Do not fabricate missing content, numbers, or speaker notes.
7. Report processing errors and limitations honestly.
8. Verify generated `.pptx` files can be reopened and read back cleanly.

## How to Read and Inspect PPTX Files

### Extract Slide Text, Tables, and Speaker Notes (`python-pptx`)
```python
from pptx import Presentation

prs = Presentation("input.pptx")
print(f"Total slides: {len(prs.slides)}")

for idx, slide in enumerate(prs.slides, start=1):
    print(f"\n<!-- Slide {idx} -->")
    for shape in slide.shapes:
        if shape.has_text_frame:
            text = shape.text_frame.text.strip()
            if text:
                print(text)
        if shape.has_table:
            for row in shape.table.rows:
                print(" | ".join(cell.text.strip() for cell in row.cells))
    if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
        notes = slide.notes_slide.notes_text_frame.text.strip()
        if notes:
            print(f"[Notes]: {notes}")
```

### Extract Embedded Images (`zipfile`)
```python
import zipfile, os

with zipfile.ZipFile("input.pptx", "r") as z:
    for name in z.namelist():
        if name.startswith("ppt/media/"):
            with open(os.path.basename(name), "wb") as f:
                f.write(z.read(name))
```

## How to Create or Edit PPTX Files

### Create a Presentation with Layouts, Tables, Charts, and Notes (`python-pptx`)
```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# Slide 1: Title Slide
s1 = prs.slides.add_slide(prs.slide_layouts[0])
s1.shapes.title.text = "Quarterly Data Science Review"
s1.placeholders[1].text = "Prepared for Executive Leadership"
s1.notes_slide.notes_text_frame.text = "Welcome and overview of key findings."

# Slide 2: Native Chart
s2 = prs.slides.add_slide(prs.slide_layouts[5])  # Title Only
s2.shapes.title.text = "Model Accuracy Comparison"
chart_data = CategoryChartData()
chart_data.categories = ["Baseline", "Random Forest", "XGBoost"]
chart_data.add_series("Accuracy (%)", (78.5, 86.2, 91.4))
s2.shapes.add_chart(
    XL_CHART_TYPE.COLUMN_CLUSTERED,
    Inches(1.5),
    Inches(1.8),
    Inches(10),
    Inches(4.8),
    chart_data,
)

prs.save("output.pptx")
```

### Design & Formatting Best Practices (from upstream)
- **One message per slide**: Avoid dense walls of text; pair concise points with charts, tables, or visuals.
- **Typography**: Use Office-safe fonts (Arial, Calibri, Cambria, Times New Roman); keep titles 36–44pt and body text ≥14pt.
- **Margins & spacing**: Maintain at least 0.5" margins and prevent text overflow.
- **Editing existing decks**: Modify `run.text` rather than `text_frame.text` to preserve font, size, and color.
- **When using `pptxgenjs`**: Never prefix hex colors with `#` (use `"1E2761"`), never share mutated option objects across `add*` calls, and never use `outEnd` on stacked bar charts.

## How to Verify Generated Output

1. Reopen the generated `.pptx` with `Presentation("output.pptx")` and verify slide count, titles, tables, chart series, and speaker notes.
2. Optionally render slides via LibreOffice (`soffice --headless --convert-to pdf output.pptx`) and `pdftoppm` to visually inspect for text overflow or overlap.

## Limitations & Unsupported Operations

- Legacy binary `.ppt` files cannot be opened directly by `python-pptx`; convert to `.pptx` via LibreOffice first.
- `python-pptx` cannot natively duplicate an existing slide with all media/relationships; use OOXML unpacking or rebuild from layout.
- SmartArt and complex SVG/EMF graphics have limited programmatic editing support in `python-pptx`.

## Error Handling & Fallbacks

- **`PackageNotFoundError` / `BadZipFile`**: File is corrupted, password-protected, or a legacy `.ppt` renamed to `.pptx`. Report the error clearly.
- **Missing LibreOffice/Poppler**: Perform programmatic verification with `python-pptx` and note that visual slide rendering was skipped.
