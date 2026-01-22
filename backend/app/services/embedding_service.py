"""
Embedding service for PDF processing and vector generation
Uses local HuggingFace embeddings (no cloud required)
"""
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
import tempfile
import os
import asyncio
from typing import List, Tuple
from functools import partial

from app.config import settings
from app.models.embedding import Embedding
from app.models.pdf import PDF
from app.services.local_storage_service import LocalStorageService


class EmbeddingService:
    """Service for generating and storing embeddings using local HuggingFace models"""
    
    def __init__(self):
        self.storage_service = LocalStorageService()
        # Use a lightweight local embedding model (runs on CPU)
        self.embeddings_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
        )
    
    async def process_pdf(
        self, 
        db: AsyncSession, 
        pdf: PDF
    ) -> Tuple[int, List[str]]:
        """
        Process a PDF: download, chunk, embed, and store
        
        Args:
            db: Database session
            pdf: PDF model instance
            
        Returns:
            Tuple: (number of chunks created, list of chunk texts)
        """
        # Download PDF from local storage
        pdf_content = await self.storage_service.download_pdf(pdf.local_path)
        
        # Save to temp file for processing
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            tmp_file.write(pdf_content)
            tmp_path = tmp_file.name
        
        try:
            # Load and extract text
            loader = PyPDFLoader(tmp_path)
            pages = loader.load()
            
            # Combine all pages
            full_text = "\n\n".join([page.page_content for page in pages])
            
            # Split into chunks
            chunks = self.text_splitter.split_text(full_text)
            
            if not chunks:
                return 0, []
            
            # Generate embeddings (Vertex AI - run sync in executor for async compatibility)
            loop = asyncio.get_event_loop()
            vectors = await loop.run_in_executor(
                None,
                self.embeddings_model.embed_documents,
                chunks
            )
            
            # Delete existing embeddings for this PDF
            await db.execute(
                delete(Embedding).where(Embedding.pdf_id == pdf.id)
            )
            
            # Store new embeddings
            for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
                embedding = Embedding(
                    pdf_id=pdf.id,
                    chunk_index=i,
                    chunk_text=chunk,
                    vector=vector
                )
                db.add(embedding)
            
            # Update PDF status
            pdf.is_ingested = True
            await db.commit()
            
            return len(chunks), chunks
            
        finally:
            # Clean up temp file
            os.unlink(tmp_path)
    
    async def search_similar(
        self,
        db: AsyncSession,
        query: str,
        user_id: int,
        pdf_ids: List[int] = None,
        top_k: int = None
    ) -> List[Tuple[Embedding, float]]:
        """
        Search for similar chunks using vector similarity
        
        Args:
            db: Database session
            query: Search query
            user_id: User ID for filtering
            pdf_ids: Optional list of PDF IDs to filter by
            top_k: Number of results to return
            
        Returns:
            List of (Embedding, similarity_score) tuples
        """
        top_k = top_k or settings.TOP_K_RESULTS
        
        # Generate query embedding (local HuggingFace - run sync in executor for async compatibility)
        loop = asyncio.get_event_loop()
        query_vector = await loop.run_in_executor(
            None,
            self.embeddings_model.embed_query,
            query
        )
        
        # Build the query with vector similarity search
        from sqlalchemy import text, bindparam
        from pgvector.sqlalchemy import Vector
        
        # Build filter conditions
        params = {"user_id": user_id}
        
        if pdf_ids:
            filter_clause = "AND p.id = ANY(:pdf_ids)"
            params["pdf_ids"] = pdf_ids
        else:
            filter_clause = ""
        
        # Convert vector to PostgreSQL array format: '[1.0, 2.0, 3.0]'
        vector_str = '[' + ','.join(str(x) for x in query_vector) + ']'
        
        # Query with cosine similarity using direct parameter binding
        sql = text(f"""
            SELECT 
                e.id,
                e.pdf_id,
                e.chunk_index,
                e.chunk_text,
                e.vector,
                p.filename,
                1 - (e.vector <=> CAST(:query_vector AS vector(384))) as similarity
            FROM embeddings e
            JOIN pdfs p ON e.pdf_id = p.id
            WHERE (p.user_id = :user_id OR p.is_public = true)
            AND p.is_ingested = true
            {filter_clause}
            ORDER BY e.vector <=> CAST(:query_vector AS vector(384))
            LIMIT :top_k
        """)
        
        params["query_vector"] = vector_str
        params["top_k"] = top_k
        
        print(f"DEBUG SEARCH: Executing query with vector length {len(query_vector)}, user_id={user_id}, top_k={top_k}")
        print(f"DEBUG SEARCH: Vector string starts with: {vector_str[:100]}")
        
        try:
            result = await db.execute(sql, params)
        except Exception as e:
            print(f"DEBUG SEARCH ERROR: {type(e).__name__}: {e}")
            raise
        
        rows = result.fetchall()
        
        print(f"DEBUG SEARCH: Query returned {len(rows)} rows")
        if rows:
            print(f"DEBUG SEARCH: First row type: {type(rows[0])}, content: {rows[0]}")
        
        # Convert to list of tuples with embedding objects
        results = []
        for row in rows:
            # Row is a tuple: (id, pdf_id, chunk_index, chunk_text, vector, filename, similarity)
            embedding = Embedding(
                id=row[0],
                pdf_id=row[1],
                chunk_index=row[2],
                chunk_text=row[3],
                vector=row[4]
            )
            # Add filename as attribute for context
            embedding.pdf_filename = row[5]
            similarity = float(row[6])
            print(f"DEBUG SEARCH: Added result - chunk {row[2]}, similarity {similarity:.4f}")
            results.append((embedding, similarity))
        
        print(f"DEBUG SEARCH: Returning {len(results)} results")
        return results
