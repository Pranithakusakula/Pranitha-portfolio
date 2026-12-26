# Document Processing API

A backend service built with FastAPI and PostgreSQL that accepts document uploads, validates files by content, extracts text in the background, and tracks processing status.

## Features

- Upload PDF, DOCX, and TXT documents (max 10 MB)
- Validate extension, MIME type, and file content signature
- Store document metadata and extracted text in PostgreSQL
- Background text extraction with queued / processing / completed / failed status
- Paginated document listing
- Retrieve document details and extracted text
- Delete document and its stored file
- Alembic database migrations
- Automated API tests with pytest

## Tech Stack

- Python, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Pydantic, Pytest, pypdf, python-docx

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt