"""
Chat schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = None
    pdf_ids: Optional[List[int]] = None  # Filter by specific PDFs


class ContextChunk(BaseModel):
    chunk_text: str
    pdf_filename: str
    similarity_score: float


class ChatResponse(BaseModel):
    response: str
    session_id: str
    context_used: List[ContextChunk]
    model_used: str
    tokens_used: Optional[int]


class ChatHistoryItem(BaseModel):
    id: int
    message: str
    response: str
    session_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    history: List[ChatHistoryItem]
    total: int
