"""
RAG service for question answering with context
Uses local mock LLM (for demo without cloud credentials)
"""
from langchain_core.messages import HumanMessage, SystemMessage
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Tuple
import uuid
import asyncio

from app.config import settings
from app.models.chat_history import ChatHistory
from app.models.embedding import Embedding
from app.services.embedding_service import EmbeddingService
from app.schemas.chat import ContextChunk


class RAGService:
    """Service for RAG-based question answering using local demo mode"""
    
    def __init__(self):
        # Mock LLM for demo (no cloud credentials needed)
        self.llm = None  # Will use mock responses
        self.embedding_service = EmbeddingService()
        self.model = "demo-local-model"
    
    def _build_context(self, chunks: List[Tuple[Embedding, float]]) -> str:
        """Build context string from retrieved chunks"""
        context_parts = []
        for i, (embedding, score) in enumerate(chunks, 1):
            source = getattr(embedding, 'pdf_filename', 'Unknown')
            context_parts.append(
                f"[Source {i}: {source}]\n{embedding.chunk_text}\n"
            )
        return "\n---\n".join(context_parts)
    
    def _build_prompt(self, query: str, context: str) -> str:
        """Build the prompt for the LLM"""
        return f"""You are a helpful assistant that answers questions based on the provided context. 
Use the context below to answer the user's question. If the answer cannot be found in the context, 
say so clearly but try to be helpful with related information if possible.

CONTEXT:
{context}

USER QUESTION:
{query}

INSTRUCTIONS:
1. Answer based primarily on the provided context
2. If you quote or reference specific information, mention which source it came from
3. If the context doesn't contain relevant information, acknowledge this
4. Be concise but thorough
5. Use bullet points or numbered lists when appropriate

ANSWER:"""
    
    async def ask(
        self,
        db: AsyncSession,
        user_id: int,
        query: str,
        session_id: Optional[str] = None,
        pdf_ids: Optional[List[int]] = None
    ) -> Tuple[str, str, List[ContextChunk], int]:
        """
        Process a user question using RAG
        
        Args:
            db: Database session
            user_id: User ID
            query: User's question
            session_id: Optional session ID for conversation tracking
            pdf_ids: Optional list of PDF IDs to filter context
            
        Returns:
            Tuple: (response, session_id, context_chunks, tokens_used)
        """
        # Generate or use provided session ID
        session_id = session_id or str(uuid.uuid4())
        
        # Retrieve relevant chunks
        similar_chunks = await self.embedding_service.search_similar(
            db=db,
            query=query,
            user_id=user_id,
            pdf_ids=pdf_ids
        )
        
        # Build context from chunks
        context = self._build_context(similar_chunks) if similar_chunks else "No relevant context found."
        
        # Build prompt
        prompt = self._build_prompt(query, context)
        
        # Demo mode: Generate simple response from context (no cloud LLM needed)
        if similar_chunks:
            # Extract key information from chunks
            answer = "Based on the provided documents, here's what I found:\n\n"
            for i, (emb, score) in enumerate(similar_chunks[:3], 1):
                source = getattr(emb, 'pdf_filename', 'Unknown')
                snippet = emb.chunk_text[:200].strip()
                answer += f"[{i}] From {source}:\n{snippet}...\n\n"
            answer += f"\nThis information comes from {len(similar_chunks)} relevant sections of your documents."
        else:
            answer = "I couldn't find relevant information in your uploaded documents to answer this question. Please try rephrasing or upload more documents related to this topic."
        
        # Estimate tokens
        tokens_used = len(prompt.split()) + len(answer.split())
        
        # Prepare context chunks for response
        context_chunks = [
            ContextChunk(
                chunk_text=emb.chunk_text[:500] + "..." if len(emb.chunk_text) > 500 else emb.chunk_text,
                pdf_filename=getattr(emb, 'pdf_filename', 'Unknown'),
                similarity_score=round(score, 4)
            )
            for emb, score in similar_chunks
        ]
        
        # Save to chat history
        chat_entry = ChatHistory(
            user_id=user_id,
            session_id=session_id,
            message=query,
            response=answer,
            context_chunks=[chunk.model_dump() for chunk in context_chunks],
            model_used=self.model,
            tokens_used=tokens_used
        )
        db.add(chat_entry)
        await db.commit()
        
        return answer, session_id, context_chunks, tokens_used
    
    async def get_history(
        self,
        db: AsyncSession,
        user_id: int,
        session_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> Tuple[List[ChatHistory], int]:
        """
        Get chat history for a user
        
        Args:
            db: Database session
            user_id: User ID
            session_id: Optional session ID to filter by
            limit: Maximum number of results
            offset: Offset for pagination
            
        Returns:
            Tuple: (list of chat history entries, total count)
        """
        from sqlalchemy import select, func
        
        # Build query
        query = select(ChatHistory).where(ChatHistory.user_id == user_id)
        count_query = select(func.count(ChatHistory.id)).where(ChatHistory.user_id == user_id)
        
        if session_id:
            query = query.where(ChatHistory.session_id == session_id)
            count_query = count_query.where(ChatHistory.session_id == session_id)
        
        # Get total count
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Get results with pagination
        query = query.order_by(ChatHistory.created_at.desc()).offset(offset).limit(limit)
        result = await db.execute(query)
        history = result.scalars().all()
        
        return list(history), total
