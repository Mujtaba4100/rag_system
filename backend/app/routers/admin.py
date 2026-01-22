"""
Admin endpoints for user management
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.user import User, UserRole
from app.models.pdf import PDF
from app.models.chat_history import ChatHistory
from app.models.embedding import Embedding
from app.schemas.admin import (
    AdminUserResponse, 
    AdminUserListResponse, 
    PasswordResetRequest,
    PasswordResetResponse,
    SystemStatsResponse
)
from app.services.auth_service import AuthService
from app.routers.auth import get_admin_user

router = APIRouter()


@router.get("/users", response_model=AdminUserListResponse)
async def list_users(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """List all users (Admin only)"""
    # Get users with counts
    result = await db.execute(
        select(User).order_by(User.created_at.desc())
    )
    users = result.scalars().all()
    
    user_responses = []
    for user in users:
        # Get PDF count
        pdf_count_result = await db.execute(
            select(func.count(PDF.id)).where(PDF.user_id == user.id)
        )
        pdf_count = pdf_count_result.scalar()
        
        # Get chat count
        chat_count_result = await db.execute(
            select(func.count(ChatHistory.id)).where(ChatHistory.user_id == user.id)
        )
        chat_count = chat_count_result.scalar()
        
        user_responses.append(
            AdminUserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                role=user.role,
                created_at=user.created_at,
                pdf_count=pdf_count,
                chat_count=chat_count
            )
        )
    
    return AdminUserListResponse(users=user_responses, total=len(user_responses))


@router.post("/reset-password", response_model=PasswordResetResponse)
async def reset_user_password(
    request: PasswordResetRequest,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Reset a user's password (Admin only)"""
    # Get user
    result = await db.execute(
        select(User).where(User.id == request.user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update password
    user.password_hash = AuthService.get_password_hash(request.new_password)
    await db.commit()
    
    return PasswordResetResponse(
        user_id=user.id,
        username=user.username,
        message="Password reset successfully"
    )


@router.get("/stats", response_model=SystemStatsResponse)
async def get_system_stats(
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Get system statistics (Admin only)"""
    # Count users
    users_result = await db.execute(select(func.count(User.id)))
    total_users = users_result.scalar()
    
    # Count PDFs
    pdfs_result = await db.execute(select(func.count(PDF.id)))
    total_pdfs = pdfs_result.scalar()
    
    # Count embeddings
    embeddings_result = await db.execute(select(func.count(Embedding.id)))
    total_embeddings = embeddings_result.scalar()
    
    # Count chats
    chats_result = await db.execute(select(func.count(ChatHistory.id)))
    total_chats = chats_result.scalar()
    
    return SystemStatsResponse(
        total_users=total_users,
        total_pdfs=total_pdfs,
        total_embeddings=total_embeddings,
        total_chats=total_chats
    )


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a user (Admin only)"""
    if user_id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    await db.delete(user)
    await db.commit()
    
    return {"message": f"User {user.username} deleted successfully"}


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    role: UserRole,
    admin: User = Depends(get_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a user's role (Admin only)"""
    if user_id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )
    
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.role = role
    await db.commit()
    
    return {"message": f"User {user.username} role updated to {role.value}"}
