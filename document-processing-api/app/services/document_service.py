from pathlib import Path
from docx import Document as DocxDocument
from pypdf import PdfReader

def extract_text(file_path: str, file_type: str) -> str:
    """Extract text from PDF, DOCX, or TXT documents."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Document file not found")

    if file_type == "pdf":
        reader = PdfReader(str(path))
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported")
        text = "\n".join(page.extract_text() or "" for page in reader.pages)

    elif file_type == "docx":
        doc = DocxDocument(str(path))
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)

    elif file_type == "txt":
        text = path.read_text(encoding="utf-8-sig")

    else:
        raise ValueError("Unsupported document type")

    if not text.strip():
        raise ValueError("No text could be extracted from document")

    return text