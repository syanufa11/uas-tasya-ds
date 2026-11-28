# Document Processing Skills for AI Agents

## 1. Overview

This document describes the four document-processing Agent Skills integrated into the `skill-ai` repository under `.github/skills/`. These skills follow the open **Agent Skills** (`SKILL.md`) specification and enable AI coding agents (GitHub Copilot Agent, Claude Code, Antigravity, etc.) to reliably read, analyze, create, edit, and validate **PDF**, **DOCX**, **CSV**, and **PPTX** files.

> **Note on Repository Initialization**: `C:\Tasya\work\skill-ai` did not previously exist on disk; the directory structure (`.github/skills/` and `docs/`) was initialized cleanly for these skills.

---

## 2. Selected GitHub Repositories and Source URLs

| Category | Source Repository | Skill Path | License | Status |
|---|---|---|---|---|
| **PDF Processing** | [`anthropics/skills`](https://github.com/anthropics/skills) | `skills/pdf/` | Apache-2.0 | Selected & adapted |
| **DOCX Processing** | [`anthropics/skills`](https://github.com/anthropics/skills) | `skills/docx/` | Apache-2.0 | Selected & adapted |
| **PPTX Processing** | [`anthropics/skills`](https://github.com/anthropics/skills) | `skills/pptx/` | Apache-2.0 | Selected & adapted |
| **CSV Processing** | [`1donatien0/data-analysis-skill`](https://github.com/1donatien0/data-analysis-skill) (reference) | `SKILL.md` | MIT | Adapted into full Python/`pandas` workflow |

### Candidates Evaluated & Rejected

- **`coffeefuelbump/csv-data-summarizer-claude-skill`** (489 stars, last pushed Oct 2025): Rejected because the repository lacks an explicit open-source `LICENSE` file and only supports read-only summarization (no CSV cleaning, transformation, delimiter/encoding handling, or export).
- **`netresearch/data-tools-skill`** (3 stars, MIT / CC-BY-SA-4.0): Rejected as primary CSV skill because it depends on external CLI binaries (`qsv`, `mlr`, `jq`) not installed by default on Windows environments.

---

## 3. Skills Integrated

1. **`pdf-processing`** (`.github/skills/pdf-processing/SKILL.md`) — Text/table/image extraction, metadata inspection, OCR workflow, PDF creation, merging, and splitting. Includes upstream `FORMS.md`, `REFERENCE.md`, and `LICENSE.txt`.
2. **`docx-processing`** (`.github/skills/docx-processing/SKILL.md`) — Reading/inspecting `.docx` structure, creating formal documents with headers/footers/page numbers/tables, and formatting-preserving edits. Includes upstream `LICENSE.txt`.
3. **`csv-processing`** (`.github/skills/csv-processing/SKILL.md`) — Safe delimiter/encoding detection, data quality inspection (missing values, duplicates), cleaning, filtering, transformation, statistical summaries, chunked large-file processing, and clean CSV export.
4. **`pptx-processing`** (`.github/skills/pptx-processing/SKILL.md`) — Extracting slide text/tables/images/notes, creating structured presentations with layouts and native charts, and design/formatting guardrails. Includes upstream `LICENSE.txt`.

---

## 4. Directory Structure

```text
C:\Tasya\work\skill-ai\
├── .github\
│   └── skills\
│       ├── pdf-processing\
│       │   ├── SKILL.md
│       │   ├── FORMS.md
│       │   ├── REFERENCE.md
│       │   └── LICENSE.txt
│       ├── docx-processing\
│       │   ├── SKILL.md
│       │   └── LICENSE.txt
│       ├── csv-processing\
│       │   └── SKILL.md
│       └── pptx-processing\
│           ├── SKILL.md
│           └── LICENSE.txt
└── docs\
    └── document-processing-skills.md
```

---

## 5. Dependencies and Installation Instructions

### Core Python Dependencies (Recommended)

```bash
pip install pdfplumber pymupdf python-docx python-pptx pandas numpy
```

### Optional Dependencies

- **PDF advanced creation / manipulation**: `pip install pypdf reportlab`
- **PDF OCR (scanned documents)**: `pip install pytesseract pdf2image` + Tesseract OCR binary + Poppler (`pdftoppm`)
- **CSV encoding detection / charts**: `pip install chardet matplotlib`
- **Node.js advanced DOCX/PPTX generation**: `npm install docx pptxgenjs`
- **Visual QA rendering / legacy `.doc` & `.ppt` conversion**: LibreOffice (`soffice`) + Poppler (`pdftoppm`)

---

## 6. Supported Capabilities

| Skill | Read & Inspect | Create | Edit / Transform | Verification |
|---|---|---|---|---|
| **PDF** | Text, tables, metadata, images, OCR (with Tesseract) | Programmatic PDF (`pymupdf` / `reportlab`) | Merge, split, rotate, watermark, encrypt | Reopen & extract text/tables; render PNG |
| **DOCX** | Paragraphs, headings, tables, headers/footers, images | Formal reports, proposals, tables, page numbers | Run-level edits; OOXML unpack/repack | Reopen with `python-docx`; optional PDF render |
| **CSV** | Auto delimiter/encoding, schema, missing/duplicate checks | Export clean UTF-8 CSV/TSV | Strip, deduplicate, filter, aggregate, chunked streaming | Reopen with `pandas` and verify shape/columns |
| **PPTX** | Slide text, tables, charts, images, speaker notes | Structured decks, layouts, native charts, notes | Run-level text edits; OOXML unpack/repack | Reopen with `python-pptx`; optional PDF render |

---

## 7. Agent Usage Examples

- **PDF**: *"Extract all tables from `report.pdf` and save them to a clean CSV without modifying the original PDF."*
- **DOCX**: *"Inspect the heading structure of `proposal.docx`, then generate an updated version `proposal_v2.docx` with a summary table and page numbers."*
- **CSV**: *"Inspect `sales_raw.csv` for missing values, duplicate rows, and delimiter issues, then export a cleaned dataset to `sales_clean.csv`."*
- **PPTX**: *"Read all slide titles and speaker notes from `deck.pptx`, and create a new summary deck `summary.pptx` with a clustered column chart."*

---

## 8. Validation and Test Results

All tests were executed in an isolated temporary directory using Python 3.11.9 with preinstalled libraries (`pymupdf`, `pdfplumber`, `python-docx`, `pandas`, `python-pptx`). No user documents were modified.

| Skill | Test Performed | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| **PDF** | Generated `sample.pdf` with title, body, and 2×2 bordered table via `pymupdf`; reopened with `pdfplumber` to extract text and tables. | 1 page, title text present, 2×2 table `[['Metric', 'Score'], ['Accuracy', '95.2%']]` extracted. | `pages=1`, text matched, `tables=[[['Metric', 'Score'], ['Accuracy', '95.2%']]]`. | **PASS** |
| **DOCX** | Created `sample.docx` with header, headings, paragraph, and 2×2 table via `python-docx`; reopened and verified structure. | Header text, ≥3 paragraphs, 1 table with cell `(1,1) == 'Verified'`. | `paragraphs=3`, `tables=1`, header and table cell verified. | **PASS** |
| **CSV** | Created semicolon-delimited `sample_raw.csv` with whitespace, 1 missing value, and 1 duplicate row; detected delimiter, inspected quality, cleaned, exported `sample_clean.csv`, and reopened. | `sep=';'`, `missing=1`, `dups=1`, cleaned file has 2 rows. | `sep=';'`, `missing=1`, `dups=1`, `clean_rows=2`. | **PASS** |
| **PPTX** | Created 2-slide `sample.pptx` with title, speaker notes, and clustered column chart via `python-pptx`; reopened and verified content. | 2 slides, title and notes preserved, chart present on slide 2. | `slides=2`, title & notes verified, `chart_found=True`. | **PASS** |

---

## 9. Known Limitations

- **PDF OCR**: `pytesseract` and Tesseract OCR binary are not preinstalled in the current test environment; scanned PDFs require installing those optional dependencies.
- **Legacy Office Formats (`.doc`, `.ppt`)**: Cannot be opened directly by `python-docx` or `python-pptx`; require LibreOffice (`soffice --headless --convert-to docx|pptx`) conversion first.
- **Visual QA Rendering**: LibreOffice (`soffice`) and Poppler (`pdftoppm`) are optional external tools; when absent, verification relies on programmatic reopening and structural assertions.
- **Large CSV Files**: Files exceeding available RAM must use `pandas.read_csv(..., chunksize=...)` or Python's streaming `csv` module.

---

## 10. References and Licenses

- **Anthropic Agent Skills (`pdf`, `docx`, `pptx`)**: https://github.com/anthropics/skills — Licensed under **Apache License 2.0** (full license text preserved in each skill's `LICENSE.txt`).
- **Data Analysis Skill (CSV reference)**: https://github.com/1donatien0/data-analysis-skill — Licensed under **MIT License**.
- **Agent Skills Open Standard**: https://github.com/github/awesome-copilot
