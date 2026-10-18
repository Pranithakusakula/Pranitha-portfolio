
from fastapi import FastAPI

from app.api.documents import router as documents_router
from app.db.database import Base, engine
from app.models.document import Document

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI application
app = FastAPI(
    title="Document Processing API",
    description="Upload, process, and retrieve documents",
    version="1.0.0",
)

# Register document routes
app.include_router(documents_router)


@app.get("/")
def home():
    return {
        "message": "Document Processing API is running!"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
