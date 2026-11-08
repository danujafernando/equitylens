from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    company_id: int
    financial_period_id:int | None
    document_type: str
    title: str
    original_filename: str
    storage_path: str
    mime_type: str
    file_size_bytes: int
    sha256_hash: str | None
    processing_status: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)
