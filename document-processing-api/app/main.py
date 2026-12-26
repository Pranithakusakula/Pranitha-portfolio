from fastapi import FastAPI
from app.api.documents import router as documents_router

app = FastAPI(
    title="Document Processing API",
    description="Upload, process, and retrieve documents",
    version="1.0.0",
)

app.include_router(documents_router, prefix="/api/v1")

@app.get("/")
def home():
    return {"message": "Document Processing API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}