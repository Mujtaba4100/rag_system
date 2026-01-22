"""
Google Cloud Storage service for PDF management
"""
from google.cloud import storage
from google.cloud.exceptions import GoogleCloudError
from fastapi import UploadFile, HTTPException, status
import uuid
from typing import Optional
import io

from app.config import settings


class GCSService:
    """Service for Google Cloud Storage operations"""
    
    def __init__(self):
        self.client = storage.Client(project=settings.GCP_PROJECT_ID)
        self.bucket_name = settings.GCS_BUCKET_NAME
        self._bucket = None
    
    @property
    def bucket(self):
        """Get or create the storage bucket"""
        if self._bucket is None:
            try:
                self._bucket = self.client.get_bucket(self.bucket_name)
            except GoogleCloudError:
                # Create bucket if it doesn't exist
                self._bucket = self.client.create_bucket(
                    self.bucket_name,
                    location="us-central1"
                )
        return self._bucket
    
    async def upload_pdf(
        self, 
        file: UploadFile, 
        user_id: int
    ) -> tuple[str, str, int]:
        """
        Upload a PDF file to GCS
        
        Returns:
            tuple: (gcs_url, stored_filename, file_size)
        """
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )
        
        # Generate unique filename
        file_extension = file.filename.split('.')[-1]
        unique_filename = f"{user_id}/{uuid.uuid4()}.{file_extension}"
        
        try:
            # Read file content
            content = await file.read()
            file_size = len(content)
            
            # Upload to GCS
            blob = self.bucket.blob(unique_filename)
            blob.upload_from_string(
                content,
                content_type='application/pdf'
            )
            
            # Generate URL
            gcs_url = f"gs://{self.bucket_name}/{unique_filename}"
            
            return gcs_url, unique_filename, file_size
            
        except GoogleCloudError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload file to GCS: {str(e)}"
            )
    
    async def download_pdf(self, gcs_url: str) -> bytes:
        """
        Download a PDF file from GCS
        
        Args:
            gcs_url: The GCS URL (gs://bucket/path)
            
        Returns:
            bytes: The file content
        """
        try:
            # Parse GCS URL
            path = gcs_url.replace(f"gs://{self.bucket_name}/", "")
            blob = self.bucket.blob(path)
            
            return blob.download_as_bytes()
            
        except GoogleCloudError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to download file from GCS: {str(e)}"
            )
    
    async def delete_pdf(self, gcs_url: str) -> bool:
        """
        Delete a PDF file from GCS
        
        Args:
            gcs_url: The GCS URL
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            path = gcs_url.replace(f"gs://{self.bucket_name}/", "")
            blob = self.bucket.blob(path)
            blob.delete()
            return True
            
        except GoogleCloudError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete file from GCS: {str(e)}"
            )
    
    def get_signed_url(self, gcs_url: str, expiration_minutes: int = 60) -> str:
        """
        Generate a signed URL for temporary access
        
        Args:
            gcs_url: The GCS URL
            expiration_minutes: URL expiration time
            
        Returns:
            str: Signed URL
        """
        from datetime import timedelta
        
        try:
            path = gcs_url.replace(f"gs://{self.bucket_name}/", "")
            blob = self.bucket.blob(path)
            
            return blob.generate_signed_url(
                version="v4",
                expiration=timedelta(minutes=expiration_minutes),
                method="GET"
            )
            
        except GoogleCloudError as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate signed URL: {str(e)}"
            )
