

import io

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_api_root_or_docs():
    """Check that the API documentation schema is available."""
    response = client.get("/openapi.json")

    assert response.status_code == 200


def test_list_documents():
    """Check that the API returns a list of documents."""
    response = client.get("/documents/")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_nonexistent_document():
    """Check that a nonexistent document returns 404."""
    response = client.get("/documents/999999")

    assert response.status_code == 404


def test_upload_document():
    """Check that a text document can be uploaded."""
    file_content = b"This is a test document for text extraction."

    response = client.post(
        "/documents/",
        files={
            "file": (
                "test_upload.txt",
                io.BytesIO(file_content),
                "text/plain",
            )
        },
    )

    assert response.status_code in (200, 201), response.text

    data = response.json()

    assert "id" in data
    assert data.get("filename") == "test_upload.txt"


def test_get_uploaded_document():
    """Check that an uploaded document can be retrieved."""
    file_content = b"Document retrieval test."

    upload_response = client.post(
        "/documents/",
        files={
            "file": (
                "test_retrieval.txt",
                io.BytesIO(file_content),
                "text/plain",
            )
        },
    )

    assert upload_response.status_code in (200, 201), (
        upload_response.text
    )

    document_id = upload_response.json()["id"]

    response = client.get(f"/documents/{document_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == document_id
    assert data["filename"] == "test_retrieval.txt"
