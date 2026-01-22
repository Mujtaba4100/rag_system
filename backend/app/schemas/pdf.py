"""
PDF schemas for request/response validation
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PDFUpload(BaseModel):
    is_public: bool = False


class PDFResponse(BaseModel):
    id: int
    filename: str
    original_filename: str
    local_path: str  # Local file path (was gcs_url)
    file_size: Optional[int]
    is_public: bool
    is_ingested: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class PDFIngestRequest(BaseModel):
    pdf_id: int


class PDFIngestResponse(BaseModel):
    pdf_id: int
    filename: str
    chunks_created: int
    status: str
    message: str


class PDFListResponse(BaseModel):
    pdfs: List[PDFResponse]
    total: int
