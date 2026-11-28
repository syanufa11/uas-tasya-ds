---
name: csv-processing
description: Use this skill whenever the user wants to read, inspect, analyze, clean, filter, transform, summarize, or export CSV/TSV tabular data files, including data quality checks, encoding/delimiter handling, and chunked processing for large datasets.
license: MIT
---

# CSV Processing Skill

Inspired by open-source Agent Skills patterns (including [`1donatien0/data-analysis-skill`](https://github.com/1donatien0/data-analysis-skill), MIT) and built around Python `pandas` and the standard library `csv` module for full read/analyze/transform/export coverage.

## When to Use This Skill

Use this skill whenever the user:
- References a `.csv` or `.tsv` file to inspect, summarize, or analyze.
- Needs data quality checks (missing values, duplicates, data types, inconsistent categories, outliers).
- Wants to filter, clean, normalize, aggregate, join, or transform tabular data.
- Needs to create or export a clean `.csv` file with specific delimiters or encodings.
- Works with large CSV files that require chunked/streaming processing.

## Supported File Formats

- **Input**: `.csv`, `.tsv`, delimiter-separated text files (`,`, `;`, `\t`, `|`), compressed CSVs (`.csv.gz`, `.csv.zip`).
- **Output**: `.csv`, `.tsv`, `.json`, `.xlsx`, Markdown summary tables.

## Required Dependencies

- **Python (primary)**:
  - `pandas` (`pip install pandas`) — data loading, inspection, cleaning, transformation, statistical summaries, and export.
  - `numpy` (`pip install numpy`) — numeric operations.
  - Python standard library `csv` — lightweight streaming, delimiter sniffing (`csv.Sniffer`), zero-dependency fallback.
- **Optional**: `chardet` (automatic encoding detection), `matplotlib` (charts).

## General Agent Rules

1. Inspect the input CSV (encoding, delimiter, shape, column names, dtypes, sample rows) before modifying anything.
2. Preserve original files unless explicitly instructed otherwise.
3. Never overwrite user files without permission; export cleaned/transformed data to a new filename (e.g., `data_cleaned.csv`).
4. Verify extracted statistics and row counts against the source file.
5. Preserve original column semantics and avoid silent type coercion (e.g., keep leading-zero IDs/ZIP codes as strings).
6. Do not fabricate missing values, rows, or statistics; report missingness explicitly.
7. Report encoding errors, malformed rows, and limitations honestly.
8. Verify exported CSV files by reopening and inspecting row count, columns, and sample rows.

## How to Read and Inspect CSV Files

### Detect Delimiter & Encoding Safely
```python
import csv
import pandas as pd


def read_csv_safe(path, nrows=None):
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            with open(path, "r", encoding=enc, newline="") as f:
                sample = f.read(4096)
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t|")
            return (
                pd.read_csv(path, encoding=enc, sep=dialect.delimiter, nrows=nrows),
                enc,
                dialect.delimiter,
            )
        except Exception:
            continue
    return pd.read_csv(path, encoding="latin-1", nrows=nrows), "latin-1", ","
```

### Data Quality & Statistical Summary
```python
df, enc, sep = read_csv_safe("input.csv")
print(f"Encoding: {enc}, Delimiter: {repr(sep)}, Shape: {df.shape}")
print("\nColumns & Types:\n", df.dtypes)
print("\nMissing Values:\n", df.isna().sum())
print("\nDuplicate Rows:", df.duplicated().sum())
print("\nNumeric Summary:\n", df.describe(include="number"))
print("\nCategorical Summary:\n", df.describe(include=["object", "category"]))
```

## How to Clean, Transform, and Export CSV Files

```python
# Clean whitespace, drop exact duplicates, handle missing values explicitly
clean_df = df.copy()
for col in clean_df.select_dtypes(include="object").columns:
    clean_df[col] = clean_df[col].str.strip()

clean_df = clean_df.drop_duplicates()

# Example filter & derived column
# filtered = clean_df[clean_df["amount"] > 0].copy()

# Export cleanly (UTF-8 without index)
clean_df.to_csv("output_cleaned.csv", index=False, encoding="utf-8")
```

### Working with Large Datasets (>100 MB) Efficiently
```python
import pandas as pd

total_rows = 0
missing_counts = None
for chunk in pd.read_csv("large_dataset.csv", chunksize=50_000):
    total_rows += len(chunk)
    c_na = chunk.isna().sum()
    missing_counts = c_na if missing_counts is None else missing_counts.add(c_na, fill_value=0)

print("Total rows:", total_rows)
print(missing_counts)
```

## How to Verify Generated Output

1. Reopen the exported CSV with `pd.read_csv("output_cleaned.csv")`.
2. Confirm expected row count, column names, delimiter, and absence of unintended `Unnamed: 0` index columns.
3. Verify no unexpected NaN values or encoding corruption were introduced.

## Limitations & Unsupported Operations

- CSV is a flat-text format and does not store formulas, cell styling, multiple sheets, or embedded charts (use `.xlsx` if those are needed).
- `csv.Sniffer` can occasionally misdetect delimiters on single-column files or files with inconsistent quoting; explicitly pass `sep` when known.
- Very large files (>1 GB) may exceed RAM if loaded monolithically into `pandas`; use `chunksize`, `usecols`, or `dtype` optimization.

## Error Handling & Fallbacks

- **`UnicodeDecodeError`**: Retry with `utf-8-sig`, `cp1252`, and `latin-1`; report the detected encoding.
- **`ParserError` (malformed rows)**: Inspect offending lines with Python's `csv.reader`, or use `on_bad_lines="warn"` and report skipped/malformed line numbers to the user.
- **`pandas` unavailable**: Fall back to Python's built-in `csv.DictReader` / `csv.DictWriter`.
