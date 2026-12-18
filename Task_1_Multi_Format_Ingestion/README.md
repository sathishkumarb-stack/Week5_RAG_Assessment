# Task 1 – Multi-Format Ingestion

## Features
- PDF extraction with OCR fallback for scanned pages (Tesseract required).
- DOCX and Excel extraction (both sheets).
- Unified `load_document(path)` returning text/source/page_or_section.
- Chunk metadata: source, page_or_section, created_date, last_synced_at, allowed_roles.
- SHA-256 incremental hashing; unchanged files are skipped.
- FastAPI background queue endpoint returning a task ID immediately.

## Setup (Windows PowerShell)
```powershell
python -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
python create_samples.py
python main.py
```
Install Tesseract OCR and ensure `tesseract.exe` is on PATH. If needed, set `pytesseract.pytesseract.tesseract_cmd` in `main.py`.

## Run API
```powershell
python -m uvicorn main:app --reload
```
POST `http://127.0.0.1:8000/ingest`, then GET `/ingest/{task_id}`.
Run `python main.py` twice to demonstrate unchanged files skipped. Modify a file and run again to demonstrate one-file re-indexing.
