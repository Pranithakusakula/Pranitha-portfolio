from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, Response, UploadFile
from sqlalchemy.orm import Session
from app.db.database import get_db, SessionLocal
from app.models.document import Document
from app.schemas.document import DocumentContentResponse, DocumentListResponse, DocumentResponse
from app.services.document_service import extract_text

router = APIRouter(prefix="/documents", tags=["Documents"])
STORAGE_DIR = Path("storage")
STORAGE_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024

def validate_content(extension: str, content: bytes) -> None:
    if extension == ".pdf" and not content.startswith(b"%PDF-"):
        raise HTTPException(415, "File content does not match PDF type")
    if extension == ".docx" and not content.startswith(b"PK\x03\x04"):
        raise HTTPException(415, "File content does not match DOCX type")
    if extension == ".txt":
        try:
            content.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise HTTPException(415, "TXT file must be valid UTF-8 text")
        if b"\x00" in content:
            raise HTTPException(415, "File content does not match TXT type")

def process_document(document_id: int) -> None:
    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if document is None:
            return
        document.status = "processing"
        db.commit()
        try:
            document.extracted_text = extract_text(str(STORAGE_DIR / document.stored_filename), document.file_type)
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

@router.post("/", status_code=201, response_model=DocumentResponse)
def upload_document(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db)):
    filename = Path(file.filename or "").name
    if not filename:
        raise HTTPException(400, "Filename is required")
    extension = Path(filename).suffix.lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(415, "Only PDF, DOCX, and TXT files are supported")
    content = file.file.read(MAX_FILE_SIZE + 1)
    if not content:
        raise HTTPException(400, "File is empty")
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(413, "File must not exceed 10 MB")
    validate_content(extension, content)

    stored_filename = f"{uuid4().hex}{extension}"
    file_path = STORAGE_DIR / stored_filename
    try:
        file_path.write_bytes(content)
        document = Document(original_filename=filename, stored_filename=stored_filename, file_type=extension[1:], file_size=len(content), status="queued")
        db.add(document)
        db.commit()
        db.refresh(document)
    except Exception:
        db.rollback()
        file_path.unlink(missing_ok=True)
        raise HTTPException(500, "Could not save the document")
    background_tasks.add_task(process_document, document.id)
    return document

@router.get("/", response_model=DocumentListResponse)
def list_documents(page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    query = db.query(Document).order_by(Document.id.desc())
    total = query.count()
    items = query.offset((page - 1) * limit).limit(limit).all()
    return {"items": items, "total": total, "page": page, "limit": limit}

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    return document

@router.get("/{document_id}/content", response_model=DocumentContentResponse)
def get_document_content(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    if document.status != "completed":
        detail = document.error_message or f"Processing not completed, status: {document.status}"
        raise HTTPException(409, detail)
    return {"id": document.id, "status": document.status, "extracted_text": document.extracted_text or ""}

@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    file_path = STORAGE_DIR / document.stored_filename
    db.delete(document)
    db.commit()
    file_path.unlink(missing_ok=True)
    return Response(status_code=204)