import io
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
BASE = "/api/v1/documents"

def upload(name="test_upload.txt", content=b"This is a test document.", mime="text/plain"):
    return client.post(f"{BASE}/", files={"file": (name, io.BytesIO(content), mime)})

def test_openapi():
    assert client.get("/openapi.json").status_code == 200

def test_list_documents():
    r = client.get(f"{BASE}/")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data["items"], list)
    assert data["total"] >= len(data["items"])

def test_get_nonexistent():
    assert client.get(f"{BASE}/999999").status_code == 404

def test_upload_and_content():
    r = upload()
    assert r.status_code == 201, r.text
    data = r.json()
    assert data["original_filename"] == "test_upload.txt"
    assert data["status"] == "queued"
    c = client.get(f"{BASE}/{data['id']}/content")
    assert c.status_code == 200
    assert "This is a test document." in c.json()["extracted_text"]

def test_reject_fake_pdf():
    r = upload("fake.pdf", b"not a pdf", "application/pdf")
    assert r.status_code == 415

def test_delete_document():
    doc_id = upload("delete_me.txt", b"bye").json()["id"]
    assert client.delete(f"{BASE}/{doc_id}").status_code == 204
    assert client.get(f"{BASE}/{doc_id}").status_code == 404

def test_reject_oversized_file():
    big = b"a" * (10 * 1024 * 1024 + 1)
    r = upload("big.txt", big)
    assert r.status_code == 413

def test_processing_failure():
    r = upload("corrupt.docx", b"PK\x03\x04not-a-real-docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    assert r.status_code == 201, r.text
    doc_id = r.json()["id"]
    status = client.get(f"{BASE}/{doc_id}")
    assert status.json()["status"] == "failed"
    assert client.get(f"{BASE}/{doc_id}/content").status_code == 409