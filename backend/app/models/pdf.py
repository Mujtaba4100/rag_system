"""
PDF model for document storage metadata
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class PDF(Base):
    __tablename__ = "pdfs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    local_path = Column(String(500), nullable=False)  # Local file path (was gcs_url)
    file_size = Column(Integer)  # in bytes
    is_public = Column(Boolean, default=False)
    is_ingested = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    owner = relationship("User", back_populates="pdfs")
    embeddings = relationship("Embedding", back_populates="pdf", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<PDF(id={self.id}, filename={self.filename}, ingested={self.is_ingested})>"
