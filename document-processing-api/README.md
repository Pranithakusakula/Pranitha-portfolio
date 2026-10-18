
# Document Processing API

A backend service built with FastAPI and PostgreSQL that accepts document uploads, validates files, extracts text, and tracks document processing status.

## Features

- Upload PDF, DOCX, and TXT documents.
- Validate uploaded file types.
- Store document metadata in PostgreSQL.
- Extract text from supported documents.
- Track processing status and errors.
- Retrieve document details and extracted text.
- List uploaded documents.
- Run automated API tests with pytest.

## Tech Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Pytest

## Project Structure

```text
document-processing-api/
├── app/
│   ├── api/
│   │   └── documents.py
│   ├── db/
│   │   └── database.py
│   ├── models/
│   │   └── document.py
│   ├── schemas/
│   │   └── document.py
│   ├── services/
│   │   └── document_service.py
│   └── main.py
├── tests/
│   └── test_documents.py
├── storage/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Prerequisites

- Python installed
- PostgreSQL installed and running
- Git (optional, for version control)

## Setup

### 1. Clone or open the project

Open the project folder in VS Code and open a terminal in that folder.

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root and configure your PostgreSQL connection using the variable expected by the application.

Example:

```env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@localhost:5432/DATABASE_NAME
```

Replace the placeholders with your own PostgreSQL username, password, and database name. Never commit your real `.env` file or database password to Git.

### 5. Start the API

```powershell
uvicorn app.main:app --reload
```

The local API will be available at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/documents/` | Upload a document |
| GET | `/documents/` | List documents |
| GET | `/documents/{id}` | Retrieve document details |

Check `/docs` for the exact request fields and response schemas supported by your implementation.

## Run Tests

```powershell
python -m pytest -v
```

The project has five automated tests covering API documentation, document listing, missing documents, uploads, and document retrieval.

## Error Handling

The API validates supported file types and returns appropriate HTTP errors for invalid uploads or documents that cannot be found.

## Security Notes

- Keep database credentials in environment variables.
- Do not commit `.env`, virtual environments, or uploaded documents containing personal information.
- Validate incoming files before processing them.

## Future Improvements

- Background document processing.
- Processing job status and result endpoints.
- Better logging and retry handling.
- Additional automated tests.
- Deployment with production configuration.

## License

For educational and demonstration purposes.
