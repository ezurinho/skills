---
name: pdf-extractor
description: "Use this skill when asked to extract text, tables, images, or metadata from a PDF file. Triggers: 'extract text from this PDF', 'get the table from this PDF', 'pull data from this PDF', 'read this PDF', 'convert PDF to text/CSV/markdown'. Handles both searchable and scanned PDFs."
compatibility: "Claude Code, Cowork, API with python/bash tools"
version: 1.0.0
---

# PDF Extractor

## Why this skill exists

PDFs come in three kinds: text-based (extract directly), scanned (need OCR), and mixed. Using the wrong method silently returns garbage. This skill detects the type first and picks the right extraction method.

## When to use

- User uploads a PDF and wants its content extracted
- User wants tables, text, or metadata from a PDF
- User wants to convert PDF content to markdown, CSV, or plain text

## Step-by-step procedure

### Step 1 — Detect PDF type

```bash
# Check page count and whether text is embedded
pdfinfo /mnt/user-data/uploads/document.pdf

# Try extracting first page text
pdftotext -f 1 -l 1 /mnt/user-data/uploads/document.pdf - | head -20
```

```python
from pypdf import PdfReader

reader = PdfReader("/mnt/user-data/uploads/document.pdf")
print(f"Pages: {len(reader.pages)}")

# Check if text is extractable
sample = reader.pages[0].extract_text()
if sample and len(sample.strip()) > 50:
    print("✅ Text-based PDF — direct extraction works")
else:
    print("⚠️ Scanned or image PDF — OCR needed")
```

### Step 2a — Extract text (text-based PDF)

```python
from pypdf import PdfReader

reader = PdfReader("/mnt/user-data/uploads/document.pdf")
all_text = []

for i, page in enumerate(reader.pages):
    text = page.extract_text()
    if text:
        all_text.append(f"--- Page {i+1} ---\n{text}")

full_text = "\n\n".join(all_text)

with open("/mnt/user-data/outputs/extracted_text.txt", "w", encoding="utf-8") as f:
    f.write(full_text)

print(f"Extracted {len(all_text)} pages of text")
```

### Step 2b — OCR scanned PDF

```python
import subprocess
import os

# Convert PDF pages to images, then OCR
pdf_path = "/mnt/user-data/uploads/scanned.pdf"
output_dir = "/tmp/pdf_pages"
os.makedirs(output_dir, exist_ok=True)

# Convert to images (requires poppler-utils)
subprocess.run([
    "pdftoppm", "-r", "300", "-png",
    pdf_path, f"{output_dir}/page"
], check=True)

# OCR each page (requires tesseract)
import pytesseract
from PIL import Image
from pathlib import Path

all_text = []
for img_path in sorted(Path(output_dir).glob("*.png")):
    img = Image.open(img_path)
    text = pytesseract.image_to_string(img, lang="eng")
    all_text.append(text)

with open("/mnt/user-data/outputs/ocr_text.txt", "w") as f:
    f.write("\n\n".join(all_text))

print(f"OCR complete: {len(all_text)} pages processed")
```

### Step 3 — Extract tables

```python
# Best for PDFs with clear table structure
import pdfplumber

with pdfplumber.open("/mnt/user-data/uploads/document.pdf") as pdf:
    for i, page in enumerate(pdf.pages):
        tables = page.extract_tables()
        for j, table in enumerate(tables):
            import pandas as pd
            df = pd.DataFrame(table[1:], columns=table[0])  # first row = header
            out = f"/mnt/user-data/outputs/table_p{i+1}_t{j+1}.csv"
            df.to_csv(out, index=False)
            print(f"Table saved: {out} ({len(df)} rows)")
```

### Step 4 — Extract metadata

```python
from pypdf import PdfReader

reader = PdfReader("/mnt/user-data/uploads/document.pdf")
meta = reader.metadata

print(f"Title: {meta.title}")
print(f"Author: {meta.author}")
print(f"Created: {meta.creation_date}")
print(f"Modified: {meta.modification_date}")
print(f"Pages: {len(reader.pages)}")
print(f"Encrypted: {reader.is_encrypted}")
```

### Step 5 — Convert to Markdown

```bash
# Using pdftotext for clean conversion
pip install marker-pdf --break-system-packages -q
marker_single /mnt/user-data/uploads/document.pdf /mnt/user-data/outputs/

# Simpler option with pandoc
pandoc /mnt/user-data/uploads/document.pdf -o /mnt/user-data/outputs/document.md
```

## Edge cases

| Situation | Fix |
|-----------|-----|
| Password-protected PDF | Ask user for password; use `reader = PdfReader(path, password="...")` |
| Scanned with no extractable text | Use OCR path (Step 2b) |
| Tables span multiple pages | Use `pdfplumber` with manual page merging |
| Text extraction garbled | Try `pdftotext` cli tool — sometimes better than pypdf |
| PDF with images only | Extract images with `page.images` in pdfplumber |
| Huge PDF (100+ pages) | Process in batches of 20 pages; report progress |

## Output format

Always report:
- Number of pages processed
- Text extraction method used (direct / OCR)
- Number of tables found (if any)
- Output file paths
- Any pages that failed to extract (and why)
