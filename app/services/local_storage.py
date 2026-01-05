"""Local filesystem storage service implementation."""

import os
import uuid
from pathlib import Path
from typing import Optional
from fastapi import status

from app.models.schemas import ExtraOptions
from app.services.base import BaseStorageService
from app.utils.exceptions import CommonException, CommonCode
from app.config import settings


class LocalStorageService(BaseStorageService):
    """Local filesystem storage service implementation."""
    
    def __init__(self):
        """Initialize local storage service."""
        self.base_path = Path(settings.local_storage_path)
        # Create base directory if it doesn't exist
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def _get_file_path(self, bucket: str, region: str, object_key: str) -> Path:
        """
        Get the full file path for an object.
        
        Args:
            bucket: Bucket name (used as subdirectory)
            region: Region (used as subdirectory)
            object_key: Object key/path
            
        Returns:
            Full file path
        """
        # Use bucket and region as directory structure
        full_path = self.base_path / bucket / region / object_key
        return full_path
    
    def _ensure_directory(self, file_path: Path) -> None:
        """Ensure the directory for a file exists."""
        file_path.parent.mkdir(parents=True, exist_ok=True)
    
    async def get_download_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """
        Generate a URL for downloading an object from local storage.
        
        For local storage, we return a special URL that the API will handle.
        Format: local://{bucket}/{region}/{object_key}
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
            extra_options: Optional extra parameters (ignored for local storage)
            
        Returns:
            Local storage URL
            
        Raises:
            CommonException: If file not found
        """
        file_path = self._get_file_path(bucket, region, object_key)
        
        if not file_path.exists():
            raise CommonException(
                CommonCode.NOT_FOUND,
                f"File not found: {object_key}",
                status.HTTP_404_NOT_FOUND
            )
        
        # Return a special URL format for local storage
        return f"local://{bucket}/{region}/{object_key}"
    
    async def get_upload_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """
        Generate a URL for uploading an object to local storage.
        
        For local storage, we return a special URL that the API will handle.
        Format: local://{bucket}/{region}/{object_key}
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
            extra_options: Optional extra parameters (ignored for local storage)
            
        Returns:
            Local storage URL
        """
        file_path = self._get_file_path(bucket, region, object_key)
        self._ensure_directory(file_path)
        
        # Return a special URL format for local storage
        return f"local://{bucket}/{region}/{object_key}"
    
    async def delete_item(
        self,
        bucket: str,
        region: str,
        object_key: str
    ) -> None:
        """
        Delete an object from local storage.
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
            
        Raises:
            CommonException: If file not found
        """
        file_path = self._get_file_path(bucket, region, object_key)
        
        if not file_path.exists():
            raise CommonException(
                CommonCode.NOT_FOUND,
                f"File not found: {object_key}",
                status.HTTP_404_NOT_FOUND
            )
        
        try:
            file_path.unlink()
        except Exception as e:
            raise CommonException(
                CommonCode.UNKNOWN,
                f"Failed to delete file: {str(e)}",
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def get_file_path(self, bucket: str, region: str, object_key: str) -> Path:
        """
        Public method to get file path.
        Used by the local storage router for direct file operations.
        """
        return self._get_file_path(bucket, region, object_key)
