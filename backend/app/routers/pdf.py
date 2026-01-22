"""
PDF management endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List

from app.database import get_db
from app.models.pdf import PDF
from app.models.user import User
from app.schemas.pdf import PDFResponse, PDFIngestRequest, PDFIngestResponse, PDFListResponse
from app.services.local_storage_service import LocalStorageService
from app.services.embedding_service import EmbeddingService
from app.routers.auth import get_current_user

router = APIRouter()


@router.post("/upload", response_model=PDFResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    is_public: bool = Form(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Upload a PDF file to local storage (demo mode)
    
    - **file**: PDF file to upload
    - **is_public**: Whether the PDF should be accessible by all users
    """
    storage_service = LocalStorageService()
    
    # Upload to local storage
    local_path, stored_filename, file_size = await storage_service.upload_pdf(
        file=file,
        user_id=current_user.id
    )
    
    # Create database record
    pdf = PDF(
        user_id=current_user.id,
        filename=stored_filename,
        original_filename=file.filename,
        local_path=local_path,
        file_size=file_size,
        is_public=is_public,
        is_ingested=False
    )
    db.add(pdf)
    await db.commit()
    await db.refresh(pdf)
    
    return pdf


@router.post("/ingest", response_model=PDFIngestResponse)
async def ingest_pdf(
    request: PDFIngestRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Process a PDF: chunk text and generate embeddings
    
    - **pdf_id**: ID of the PDF to ingest
    """
    # Get PDF
    result = await db.execute(
        select(PDF).where(PDF.id == request.pdf_id)
    )
    pdf = result.scalar_one_or_none()
    
    if not pdf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF not found"
        )
    
    # Check ownership
    if pdf.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to ingest this PDF"
        )
    
    # Process PDF
    embedding_service = EmbeddingService()
    chunks_created, _ = await embedding_service.process_pdf(db, pdf)
    
    return PDFIngestResponse(
        pdf_id=pdf.id,
        filename=pdf.original_filename,
        chunks_created=chunks_created,
        status="success",
        message=f"Successfully created {chunks_created} embeddings"
    )


@router.get("/list", response_model=PDFListResponse)
async def list_pdfs(
    include_public: bool = True,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List all PDFs accessible by the current user
    
    - **include_public**: Include public PDFs from other users
    """
    from sqlalchemy import or_
    
    query = select(PDF)
    
    if include_public:
        query = query.where(
            or_(PDF.user_id == current_user.id, PDF.is_public == True)
        )
    else:
        query = query.where(PDF.user_id == current_user.id)
    
    query = query.order_by(PDF.created_at.desc())
    
    result = await db.execute(query)
    pdfs = result.scalars().all()
    
    return PDFListResponse(pdfs=list(pdfs), total=len(pdfs))


@router.get("/{pdf_id}", response_model=PDFResponse)
async def get_pdf(
    pdf_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific PDF by ID"""
    result = await db.execute(
        select(PDF).where(PDF.id == pdf_id)
    )
    pdf = result.scalar_one_or_none()
    
    if not pdf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF not found"
        )
    
    # Check access
    if pdf.user_id != current_user.id and not pdf.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this PDF"
        )
    
    return pdf


@router.delete("/{pdf_id}")
async def delete_pdf(
    pdf_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a PDF and its embeddings"""
    result = await db.execute(
        select(PDF).where(PDF.id == pdf_id)
    )
    pdf = result.scalar_one_or_none()
    
    if not pdf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF not found"
        )
    
    # Check ownership
    if pdf.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this PDF"
        )
    
    # Delete from local storage
    storage_service = LocalStorageService()
    await storage_service.delete_pdf(pdf.local_path)
    
    # Delete from database (cascades to embeddings)
    await db.delete(pdf)
    await db.commit()
    
    return {"message": "PDF deleted successfully", "pdf_id": pdf_id}


@router.get("/{pdf_id}/download-url")
async def get_download_url(
    pdf_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get the download info for a PDF (local storage demo)"""
    result = await db.execute(
        select(PDF).where(PDF.id == pdf_id)
    )
    pdf = result.scalar_one_or_none()
    
    if not pdf:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF not found"
        )
    
    # Check access
    if pdf.user_id != current_user.id and not pdf.is_public:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this PDF"
        )
    
    # For local storage, return the local path info
    storage_service = LocalStorageService()
    full_path = storage_service.get_full_path(pdf.local_path)
    
    return {"download_path": full_path, "filename": pdf.original_filename}
