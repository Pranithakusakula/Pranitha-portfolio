# Document Processing API

A backend service built with FastAPI and PostgreSQL that accepts document uploads, validates files by content, extracts text in the background, and tracks processing status.

## Features

- Upload PDF, DOCX, and TXT documents (max 10 MB)
- Validate extension and file content signature, not only filename or MIME type
- Generate safe server-side filenames with UUID, preventing path traversal
- Store document metadata and extracted text in PostgreSQL
- Background text extraction with queued / processing / completed / failed status
- Paginated document listing
- Retrieve document details and extracted text
- Delete document and its stored file
- Alembic database migrations
- Automated API tests with pytest

## Tech Stack

- Python, FastAPI, PostgreSQL, SQLAlchemy, Alembic, Pydantic, Pytest, pypdf, python-docx

## Architecture

- `app/api/` - API routes, upload validation, background processing trigger
- `app/schemas/` - Pydantic request/response schemas
- `app/models/` - SQLAlchemy database models
- `app/services/` - Text extraction logic for PDF, DOCX, and TXT
- `app/db/` - Database configuration and session handling
- `alembic/` - Database migrations
- `storage/` - Uploaded files with generated names, not exposed in API responses
- `tests/` - Automated API tests

Upload flow: validate file, save with UUID filename, save metadata with status `queued`, extract text in background, update status to `completed` or `failed` with error details.

## Setup

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file based on `.env.example`:

```text
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@localhost:5432/DATABASE_NAME
```

Run migrations and start the server:

```powershell
alembic upgrade head
uvicorn app.main:app --reload
```

Open interactive documentation at `http://127.0.0.1:8000/docs`.

## API Endpoints

| Method | Endpoint | Purpose |
| --- | --- | --- |
| POST | `/api/v1/documents/` | Upload a document |
| GET | `/api/v1/documents/?page=1&limit=20` | List documents with pagination |
| GET | `/api/v1/documents/{id}` | Get metadata and status |
| GET | `/api/v1/documents/{id}/content` | Get extracted text |
| DELETE | `/api/v1/documents/{id}` | Delete document and file |
| GET | `/health` | Check service health |

## Examples

Upload:
```powershell
curl.exe -X POST http://127.0.0.1:8000/api/v1/documents/ -F "file=@test.txt"
```

Check status:
```powershell
curl.exe http://127.0.0.1:8000/api/v1/documents/1
```

Get extracted text:
```powershell
curl.exe http://127.0.0.1:8000/api/v1/documents/1/content
```

Failure case, fake PDF is rejected with `415`:
```powershell
curl.exe -X POST http://127.0.0.1:8000/api/v1/documents/ -F "file=@fake.pdf"
```

Delete:
```powershell
curl.exe -X DELETE http://127.0.0.1:8000/api/v1/documents/1
```

## Tests

```powershell
python -m pytest -v
```

Tests cover successful upload, listing, missing ID, fake file rejection, oversized file rejection, processing failure, and deletion.

## Known Limitations

- Uses FastAPI BackgroundTasks, so jobs are lost if the server crashes during processing. A Redis and Celery worker would be the next step for reliability and retries.
- No user authentication yet, so document ownership checks are not implemented.
- Files are stored on local disk, not object storage such as S3.
- Encrypted PDFs and scanned image PDFs without a text layer are not supported.