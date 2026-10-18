
from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.db.database import get_db, SessionLocal
from app.models.document import Document
from app.services.document_service import extract_text


router = APIRouter(prefix="/documents", tags=["Documents"])

STORAGE_DIR = Path("storage")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024

CONTENT_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    ),
    ".txt": "text/plain",
}


def process_document(document_id: int) -> None:
    """Extract text from a document using a background task."""
    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if document is None:
            return

        document.status = "processing"
        db.commit()

        try:
            document.extracted_text = extract_text(
                document.file_path,
                document.content_type,
            )
            document.status = "completed"
            document.error_message = None

        except Exception as exc:
            document.status = "failed"
            document.error_message = str(exc)[:1000]

        db.commit()

    except Exception:
        db.rollback()

    finally:
        db.close()


def save_document(
    file: UploadFile,
    background_tasks: BackgroundTasks,
    db: Session,
) -> dict:
    """Validate, save, and schedule a document for processing."""

    filename = Path(file.filename or "").name

    if not filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required",
        )

    extension = Path(filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX, and TXT files are supported",
        )

    # Read at most 10 MB + 1 byte to detect oversized files.
    content = file.file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="File is empty",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File must not exceed 10 MB",
        )

    saved_name = f"{uuid4().hex}_{filename}"
    file_path = STORAGE_DIR / saved_name

    try:
        file_path.write_bytes(content)

        document = Document(
            filename=filename,
            file_path=str(file_path),
            content_type=CONTENT_TYPES[extension],
            status="pending",
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        background_tasks.add_task(
            process_document,
            document.id,
        )

        return {
            "id": document.id,
            "filename": document.filename,
            "status": document.status,
            "message": (
                "Document uploaded; processing has been scheduled."
            ),
        }

    except Exception as exc:
        db.rollback()
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Could not save the document",
        ) from exc


@router.post("/", status_code=201)
def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a document using POST /documents/."""
    return save_document(file, background_tasks, db)


@router.get("/")
def list_documents(
    db: Session = Depends(get_db),
):
    """List all uploaded documents."""
    documents = (
        db.query(Document)
        .order_by(Document.id.desc())
        .all()
    )

    return [
        {
            "id": doc.id,
            "filename": doc.filename,
            "status": doc.status,
            "created_at": doc.created_at,
        }
        for doc in documents
    ]


@router.get("/{document_id}")
def get_document(
    document_id: int,
    db: Session = Depends(get_db),
):
    """Retrieve a document and its processing results."""

    document = (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return {
        "id": document.id,
        "filename": document.filename,
        "status": document.status,
        "extracted_text": document.extracted_text,
        "error_message": document.error_message,
        "created_at": document.created_at,
        "updated_at": document.updated_at,
    }
