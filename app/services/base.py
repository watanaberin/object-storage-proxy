"""Base storage service interface."""

from abc import ABC, abstractmethod
from typing import Optional

from app.models.schemas import ExtraOptions


class BaseStorageService(ABC):
    """Abstract base class for storage services."""
    
    @abstractmethod
    async def get_download_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """
        Generate a pre-signed URL for downloading an object.
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
            extra_options: Optional extra parameters
            
        Returns:
            Pre-signed download URL
            
        Raises:
            CommonException: If object not found or other errors
        """
        pass
    
    @abstractmethod
    async def get_upload_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """
        Generate a pre-signed URL for uploading an object.
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
            extra_options: Optional extra parameters
            
        Returns:
            Pre-signed upload URL
        """
        pass
    
    @abstractmethod
    async def delete_item(
        self,
        bucket: str,
        region: str,
        object_key: str
    ) -> None:
        """
        Delete an object from storage.
        
        Args:
            bucket: Bucket name
            region: Storage region
            object_key: Object key/path
        """
        pass
