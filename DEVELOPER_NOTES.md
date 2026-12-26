# Developer Notes — `document-automation-toolkit`

A concise handoff guide documenting how each script works, why the repo is configured the way it is, known quirks, and suggested next steps.

---

## 1. File-by-File Map

| Path | Role | Interface |
|---|---|---|
| `doc.sh` | Runs `ocrmypdf --force-ocr` on every `*.pdf` in the current directory → `*_ocr.pdf`. | No args (cwd) |
| `docling_pdf_to_text.py` | Converts `input_dir/*.pdf` to Markdown and saves each as `output_dir/<stem>.txt` via Docling's `DocumentConverter`. | Positional CLI args: `input_dir output_dir` |
| `docling_extract_tables.py` | Extracts detected tables from `input_dir/*.pdf` to `output_dir/<stem>_table_<i>.xlsx` using `TableStructureV2Options(do_cell_matching=True)`. | Positional CLI args: `input_dir output_dir` |
| `extract.py` | Bank-statement line extractor: Pass 1 uses `pdfplumber.extract_text(layout=True)`; Pass 2 falls back to `PyMuPDF` (`dpi=150`) + lazy-loaded `EasyOCR` (`gpu=False`) on pages with zero matched lines. | No args (`glob.glob('*.pdf')` in cwd) |
| `samples/sample_bank_statement.pdf` | 100% fictional bank statement (*Example Commercial Bank*, *Northwind Paper Supply LLC*, `0000-0000-0042`, 6 balanced USD transactions: `10,000.00` → `12,707.25`). Generated with `reportlab`. | Test fixture |
| `samples/sample_bank_statement_expected.txt` | Expected line-level output from `extract.py` against the sample PDF (verified 6/6 against `date_pattern`). | Test fixture |
| `requirements.txt` | Runtime deps: `docling`, `pdfplumber`, `PyMuPDF`, `easyocr`, `numpy`, `pandas`, `openpyxl`. (`ocrmypdf` + Tesseract are system packages.) | Packaging |
| `.env.example` | Optional placeholder config documenting future env knobs. **Not loaded by current scripts.** | Config template |
| `.gitignore` | Blocks `.env`, client docs (`*.pdf`, `*.xlsx`, `*.xls`, `*.csv`, `*.txt`), and common work folders (`input/`, `output/`, `pdfs/`, `statements/`, `ocr_output/`), while whitelisting `!requirements.txt` and `!samples/sample_bank_statement*`. | Git safety |

---

## 2. Script Details & Gotchas

### `extract.py`
- **Regex:** Matches leading `DD/MM`, `MM/DD`, `DD/MM/YYYY`, or `DD Mon` (case-insensitive):
  ```python
  r'^\s*(?:\d{1,2}/\d{1,2}(?:/\d{2,4})?|\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)\b'
  ```
- **Lazy EasyOCR loading:** `reader` is global and initialized only if a page produces `lines_extracted_on_page == 0`. If `easyocr` isn't installed, it catches `ImportError` and writes a `# Skipping OCR ...` comment to the `.txt` output instead of crashing.
- **Channel stripping:** Converts 4-channel RGBA pixmaps (`pix.n == 4`) to 3-channel RGB before handing `numpy` arrays to EasyOCR.
- **Quirk:** Always writes `<pdf_stem>.txt` in the same directory as the PDF (which is cwd). Writes `"No transactions found in this PDF (Even after OCR attempt)."` if nothing matches.
- **Alpha/output limitation:** Raw matched lines only — does not parse `Date | Description | Debit | Credit | Balance`, handle ISO dates (`2026-01-03`), handle `Mon DD`, or stitch multi-line wrapped descriptions.

### `docling_extract_tables.py`
- **OCR is commented out:** Line `pipeline_options.do_ocr = True` is intentionally commented out for speed on native PDFs. Uncomment it (or pre-run `doc.sh`) for scanned PDFs.
- **One workbook per table:** Each table writes `<stem>_table_<i>.xlsx` with `index=False`.

### `doc.sh`
- No shebang (`#!/usr/bin/env bash`) and no `nullglob`, so running it in a folder with **no** PDFs passes literal `./*.pdf` to `ocrmypdf`.
- Always double-check before running on already-processed folders so `*_ocr_ocr.pdf` isn't produced.

---

## 3. Privacy Design Decisions

- `.gitignore` defaults to **deny all documents** (`*.pdf`, `*.xlsx`, `*.xls`, `*.csv`, `*.txt`) so accounting/audit users can safely work inside the repo folder without risking committing client statements.
- Only `requirements.txt` and the two explicitly named fictional files inside `samples/` are whitelisted.
- All processing runs locally/offline (aside from EasyOCR's one-time ~100 MB model download on first OCR run).

---

## 4. Recommended Next Improvements

1. Add `argparse` (`--input`, `--output`, `--ocr`, `--dpi`, `--gpu`) to `extract.py` and add a safe `#!/usr/bin/env bash` + `shopt -s nullglob` guard to `doc.sh`.
2. Add a structured bank-statement parser outputting CSV/XLSX with balance reconciliation checks (`opening + credits - debits == closing`).
3. Extend `extract.py`'s date regex to support ISO (`YYYY-MM-DD`) and `Mon DD` formats plus wrapped description lines.
4. Wire optional `.env` loading via `python-dotenv` only if persistent defaults are actually needed.
5. Add `pytest` tests verifying `extract.py` against `samples/sample_bank_statement.pdf` and `samples/sample_bank_statement_expected.txt`.
6. *(Optional)* Consider merging the 3 separate Camelot/pdfplumber scripts from `Work/BitForge Labs/Data organizer/` (`came.py`, `merge.py`, `pdf.py`) — if you do, fix the `output/` vs `Output/` directory case mismatch between `came.py` and `merge.py` on Linux.
