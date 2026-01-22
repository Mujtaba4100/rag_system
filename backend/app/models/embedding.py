"""
Embedding model for vector storage with pgvector
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

from app.database import Base


class Embedding(Base):
    __tablename__ = "embeddings"
    
    id = Column(Integer, primary_key=True, index=True)
    pdf_id = Column(Integer, ForeignKey("pdfs.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)  # Position in document
    chunk_text = Column(Text, nullable=False)
    vector = Column(Vector(384))  # all-MiniLM-L6-v2 dimension
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    pdf = relationship("PDF", back_populates="embeddings")
    
    def __repr__(self):
        return f"<Embedding(id={self.id}, pdf_id={self.pdf_id}, chunk_index={self.chunk_index})>"
