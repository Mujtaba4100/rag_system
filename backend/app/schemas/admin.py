"""
Admin schemas for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.models.user import UserRole


class AdminUserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: UserRole
    created_at: datetime
    pdf_count: Optional[int] = 0
    chat_count: Optional[int] = 0
    
    class Config:
        from_attributes = True


class AdminUserListResponse(BaseModel):
    users: List[AdminUserResponse]
    total: int


class PasswordResetRequest(BaseModel):
    user_id: int
    new_password: str = Field(..., min_length=6)


class PasswordResetResponse(BaseModel):
    user_id: int
    username: str
    message: str


class SystemStatsResponse(BaseModel):
    total_users: int
    total_pdfs: int
    total_embeddings: int
    total_chats: int
