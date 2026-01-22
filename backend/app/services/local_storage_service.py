"""
Local storage service for PDF management (Demo version)
Replaces GCS for local development and demos without cloud dependencies
"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from typing import Tuple

from app.config import settings


class LocalStorageService:
    """Service for local file system storage operations (Demo)"""
    
    def __init__(self):
        self.storage_path = Path(settings.LOCAL_PDF_STORAGE_PATH)
        self._ensure_storage_exists()
    
    def _ensure_storage_exists(self):
        """Create storage directory if it doesn't exist"""
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def _get_user_folder(self, user_id: int) -> Path:
        """Get or create user-specific storage folder"""
        user_folder = self.storage_path / str(user_id)
        user_folder.mkdir(parents=True, exist_ok=True)
        return user_folder
    
    async def upload_pdf(
        self, 
        file: UploadFile, 
        user_id: int
    ) -> Tuple[str, str, int]:
        """
        Upload a PDF file to local storage
        
        Args:
            file: The uploaded file
            user_id: User ID for organizing files
            
        Returns:
            Tuple: (local_path, stored_filename, file_size)
        """
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )
        
        # Generate unique filename
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        stored_filename = f"{user_id}/{unique_filename}"
        
        # Get user folder and full path
        user_folder = self._get_user_folder(user_id)
        file_path = user_folder / unique_filename
        
        try:
            # Read file content
            content = await file.read()
            file_size = len(content)
            
            # Write to local storage
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(content)
            
            # Return relative path from storage root
            local_path = str(file_path.relative_to(self.storage_path.parent))
            
            return local_path, stored_filename, file_size
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file locally: {str(e)}"
            )
    
    async def download_pdf(self, local_path: str) -> bytes:
        """
        Download/read a PDF file from local storage
        
        Args:
            local_path: The local path to the file
            
        Returns:
            bytes: The file content
        """
        try:
            # Handle both relative and absolute paths
            if os.path.isabs(local_path):
                file_path = Path(local_path)
            else:
                # Reconstruct path from storage
                file_path = self.storage_path.parent / local_path
            
            if not file_path.exists():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"File not found: {local_path}"
                )
            
            async with aiofiles.open(file_path, 'rb') as f:
                return await f.read()
                
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to read file: {str(e)}"
            )
    
    async def delete_pdf(self, local_path: str) -> bool:
        """
        Delete a PDF file from local storage
        
        Args:
            local_path: The local path to the file
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            if os.path.isabs(local_path):
                file_path = Path(local_path)
            else:
                file_path = self.storage_path.parent / local_path
            
            if file_path.exists():
                os.remove(file_path)
                return True
            return False
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete file: {str(e)}"
            )
    
    def get_full_path(self, local_path: str) -> str:
        """Get the absolute path for a local_path"""
        if os.path.isabs(local_path):
            return local_path
        return str(self.storage_path.parent / local_path)
