# Document Automation Toolkit

Offline, privacy-first command-line utilities for **accounting, bookkeeping, and audit firms** to convert PDFs, scanned statements, and financial tables into searchable PDFs, Markdown/text, and Excel workbooks.

## The Problem

Accounting and audit teams routinely receive client records in inconsistent PDF formats — native exports from banking portals, flattened scans, multi-page schedules, and emailed invoices. Manually re-keying bank transactions and copying tables into Excel wastes billable hours and introduces transcription errors. At the same time, uploading confidential client statements to third-party cloud converters or LLM APIs raises data-privacy and engagement-compliance concerns.

**Document Automation Toolkit** keeps processing **100% local** on your machine using open-source Python and OCR tooling.

## Features

| Script | Purpose | Input → Output |
|---|---|---|
| `doc.sh` | Force-OCR a folder of scanned PDFs into searchable PDFs | `./*.pdf` → `*_ocr.pdf` |
| `docling_pdf_to_text.py` | Batch-convert PDFs to structured Markdown saved as `.txt` | `<input_dir>/*.pdf` → `<output_dir>/*.txt` |
| `docling_extract_tables.py` | Detect and extract PDF tables (e.g., ledgers, trial balances, schedules) to Excel | `<input_dir>/*.pdf` → `<output_dir>/<name>_table_<i>.xlsx` |
| `extract.py` | Extract date-prefixed bank-statement transaction lines, with automatic EasyOCR fallback on scanned pages | `./*.pdf` → `./<name>.txt` |

## Tech Stack

- **Python 3.10+**
- **[Docling](https://github.com/DS4SD/docling)** (`TableStructureV2Options` with cell matching) — PDF layout, Markdown export, and table extraction
- **pdfplumber** — layout-preserving text extraction for native bank-statement PDFs
- **PyMuPDF (`fitz`)** — renders scanned PDF pages to images for OCR
- **EasyOCR** — lazy-loaded offline OCR fallback (CPU mode by default)
- **pandas & openpyxl** — exports extracted tables to `.xlsx`
- **OCRmyPDF** (system CLI, for `doc.sh`)

## Installation

```bash
git clone https://github.com/<your-username>/document-automation-toolkit.git
cd document-automation-toolkit

python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
```

For `doc.sh`, install `ocrmypdf` (and Tesseract) via your OS package manager:

```bash
# Ubuntu / Debian
sudo apt install ocrmypdf tesseract-ocr

# macOS (Homebrew)
brew install ocrmypdf
```

> **Note on EasyOCR:** On the first scanned page processed by `extract.py`, EasyOCR downloads its English recognition model weights (~100 MB). Subsequent runs work completely offline. If you only process native text PDFs, you can skip installing `easyocr` — `extract.py` catches the missing import and notes skipped scanned pages.

## How to Run

### 1. Force-OCR scanned PDFs (`doc.sh`)

Run inside a folder containing scanned PDFs:

```bash
bash /path/to/doc.sh
```

Each `statement.pdf` produces `statement_ocr.pdf`.

### 2. Convert PDFs to text/Markdown (`docling_pdf_to_text.py`)

```bash
python docling_pdf_to_text.py ./input ./output_text
```

### 3. Extract PDF tables to Excel (`docling_extract_tables.py`)

```bash
python docling_extract_tables.py ./input ./output_tables
```

Each detected table is saved as `<pdf_stem>_table_0.xlsx`, `<pdf_stem>_table_1.xlsx`, etc.

### 4. Extract bank-statement transaction lines (`extract.py`)

Place PDFs in your working directory (or `cd` into your folder of statements) and run:

```bash
python /path/to/extract.py
```

For each `*.pdf` in the current directory:
- **Pass 1 (`pdfplumber`):** extracts lines matching leading dates (e.g., `12/31`, `12/31/2026`, `31 Jan`).
- **Pass 2 (`PyMuPDF` + `EasyOCR`):** if zero date-prefixed lines are found on a page, renders the page at `150 DPI` and runs OCR, appending `(Extracted via OCR)` to matched lines.

## Example with the Included Fictional Sample

The repository includes a **completely invented** bank statement (`samples/sample_bank_statement.pdf`) for testing:
- **Bank:** Example Commercial Bank *(fictional)*
- **Account Holder:** Northwind Paper Supply LLC *(fictional)*
- **Account Number:** `0000-0000-0042` (`USD`)
- **Period:** `01 Jan 2026 - 31 Jan 2026` (Opening: `10,000.00`, Closing: `12,707.25`)

Run `extract.py` against a copy of the sample (working inside `samples/` or a temp folder):

```bash
mkdir -p work && cp samples/sample_bank_statement.pdf work/
cd work
python ../extract.py
cat sample_bank_statement.txt
```

Expected output (see `samples/sample_bank_statement_expected.txt`):

```text
03 Jan 2026  Client Payment - Contoso Retail Ltd                   4,250.00   14,250.00
07 Jan 2026  Office Rent - Harbor Plaza Properties     2,100.00               12,150.00
12 Jan 2026  Paper Stock - Acme Packaging Supply         875.50               11,274.50
18 Jan 2026  Utility Bill - Sample Municipal Power       342.25               10,932.25
24 Jan 2026  Client Payment - Fabrikam Logistics                   1,800.00   12,732.25
29 Jan 2026  Bank Service Fee - Monthly Maintenance       25.00               12,707.25
```

You can also test table/Markdown extraction on the same fictional PDF:

```bash
python docling_pdf_to_text.py ./samples ./output_text
python docling_extract_tables.py ./samples ./output_tables
```

## Privacy & Client Confidentiality

- **Local execution only:** No documents are sent to cloud APIs or external LLMs.
- **Git safety:** `.gitignore` blocks all `*.pdf`, `*.xlsx`, `*.xls`, `*.csv`, `*.txt`, and common client-document folders (`input/`, `output/`, `pdfs/`, `statements/`, `ocr_output/`) so real engagement files are never accidentally committed. Only `requirements.txt` and the fictional files under `samples/` are whitelisted.
- **Audit verification:** Always reconcile extracted totals against statement opening/closing balances before relying on outputs in working papers.

## Limitations

- **Line-level extraction in `extract.py`:** Outputs raw matched lines to `.txt` — it does **not** split rows into structured `Date | Description | Debit | Credit | Balance` Excel columns or reconcile running balances.
- **Date pattern assumptions:** `extract.py` matches lines starting with `DD/MM`, `MM/DD`, `DD/MM/YYYY`, or `DD Mon` (case-insensitive). ISO dates (`2026-01-03`), `Jan 03`, or multi-line wrapped descriptions are not captured.
- **No CLI arguments in `extract.py` / `doc.sh`:** Both operate only on `*.pdf` in the current working directory.
- **OCR disabled by default in `docling_extract_tables.py`:** Scanned PDFs require uncommenting `pipeline_options.do_ocr = True` or pre-processing with `doc.sh`.
- **CPU OCR speed:** `extract.py` initializes EasyOCR with `gpu=False` at `150 DPI`; large scanned multi-page statements can be slow and may misread low-contrast figures.
- **`.env.example` not wired yet:** Scripts currently use CLI arguments and hardcoded defaults rather than reading environment variables.
- **No automated tests yet.**

## Roadmap

- [ ] Structured CSV/XLSX parser for `extract.py` (`Date`, `Description`, `Debit`, `Credit`, `Balance`) with balance-reconciliation checks
- [ ] CLI arguments (`--input`, `--output`, `--ocr`, `--dpi`, `--gpu`) across all scripts
- [ ] Support for additional date formats (`YYYY-MM-DD`, `Mon DD`) and multi-line transaction wrapping
- [ ] Automated pytest suite using the fictional sample statement

## License

MIT License — see [LICENSE](LICENSE).
