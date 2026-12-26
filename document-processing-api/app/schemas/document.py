from datetime import datetime
from pydantic import BaseModel, ConfigDict

class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    file_type: str
    file_size: int
    status: str
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

class DocumentContentResponse(BaseModel):
    id: int
    status: str
    extracted_text: str

class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    limit: int