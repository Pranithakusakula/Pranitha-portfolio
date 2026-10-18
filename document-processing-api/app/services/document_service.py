

from pathlib import Path

from docx import Document as DocxDocument
from pypdf import PdfReader


def extract_text(file_path: str, content_type: str) -> str:
    """Extract text from PDF, DOCX, or TXT documents."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Document file not found")

    if content_type == "application/pdf":
        reader = PdfReader(str(path))

        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported")

        return "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    if content_type == (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    ):
        doc = DocxDocument(str(path))
        return "\n".join(
            paragraph.text for paragraph in doc.paragraphs
        )

    if content_type == "text/plain":
        return path.read_text(encoding="utf-8-sig")

    raise ValueError("Unsupported document type")
