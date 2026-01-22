"""
Chat endpoints for RAG-based Q&A
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from app.database import get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse, ChatHistoryResponse, ChatHistoryItem
from app.services.rag_service import RAGService
from app.routers.auth import get_current_user

router = APIRouter()


@router.post("/ask", response_model=ChatResponse)
async def ask_question(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Ask a question and get a RAG-based response
    
    - **message**: The question to ask
    - **session_id**: Optional session ID for conversation tracking
    - **pdf_ids**: Optional list of PDF IDs to limit context to
    """
    rag_service = RAGService()
    
    response, session_id, context_chunks, tokens_used = await rag_service.ask(
        db=db,
        user_id=current_user.id,
        query=request.message,
        session_id=request.session_id,
        pdf_ids=request.pdf_ids
    )
    
    return ChatResponse(
        response=response,
        session_id=session_id,
        context_used=context_chunks,
        model_used=rag_service.model,
        tokens_used=tokens_used
    )


@router.get("/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    session_id: Optional[str] = Query(None, description="Filter by session ID"),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get chat history for the current user
    
    - **session_id**: Optional session ID to filter by
    - **limit**: Maximum number of results (default: 50)
    - **offset**: Offset for pagination
    """
    rag_service = RAGService()
    
    history, total = await rag_service.get_history(
        db=db,
        user_id=current_user.id,
        session_id=session_id,
        limit=limit,
        offset=offset
    )
    
    return ChatHistoryResponse(
        history=[ChatHistoryItem.model_validate(h) for h in history],
        total=total
    )


@router.get("/sessions")
async def get_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get list of unique session IDs for the user"""
    from sqlalchemy import select, distinct, func
    from app.models.chat_history import ChatHistory
    
    query = select(
        ChatHistory.session_id,
        func.min(ChatHistory.created_at).label('started_at'),
        func.max(ChatHistory.created_at).label('last_message'),
        func.count(ChatHistory.id).label('message_count')
    ).where(
        ChatHistory.user_id == current_user.id
    ).where(
        ChatHistory.session_id.isnot(None)
    ).group_by(
        ChatHistory.session_id
    ).order_by(
        func.max(ChatHistory.created_at).desc()
    )
    
    result = await db.execute(query)
    sessions = result.fetchall()
    
    return {
        "sessions": [
            {
                "session_id": s.session_id,
                "started_at": s.started_at,
                "last_message": s.last_message,
                "message_count": s.message_count
            }
            for s in sessions
        ]
    }
