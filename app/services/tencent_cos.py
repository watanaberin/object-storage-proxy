"""Tencent Cloud COS storage service."""

from typing import Optional
from qcloud_cos import CosConfig, CosS3Client
from qcloud_cos.cos_exception import CosServiceError
from fastapi import status

from app.config import settings
from app.models.schemas import ExtraOptions
from app.services.base import BaseStorageService
from app.utils.exceptions import CommonException, CommonCode


class TencentCOSService(BaseStorageService):
    """Tencent Cloud COS storage service implementation."""
    
    def _get_cos_client(self, region: str) -> CosS3Client:
        """
        Get COS client for the specified region.
        
        Args:
            region: COS region
            
        Returns:
            CosS3Client instance
        """
        config = CosConfig(
            Region=region,
            SecretId=settings.access_key,
            SecretKey=settings.secret_key,
            Scheme='https'
        )
        return CosS3Client(config)
    
    async def _is_exist(
        self,
        client: CosS3Client,
        bucket: str,
        object_key: str
    ) -> bool:
        """
        Check if object exists in COS bucket.
        
        Args:
            client: COS client
            bucket: Bucket name
            object_key: Object key
            
        Returns:
            True if object exists, False otherwise
        """
        try:
            client.head_object(Bucket=bucket, Key=object_key)
            return True
        except CosServiceError:
            return False
        except Exception:
            return False
    
    async def get_download_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """Generate pre-signed download URL for Tencent COS."""
        client = self._get_cos_client(region)
        
        # Check if object exists
        if not await self._is_exist(client, bucket, object_key):
            raise CommonException(
                CommonCode.NOT_FOUND,
                "No this File",
                status.HTTP_404_NOT_FOUND
            )
        
        # Prepare parameters
        expires = (
            extra_options.expired_second
            if extra_options and extra_options.expired_second
            else settings.default_url_expired_second
        )
        
        # Generate pre-signed URL
        url = client.get_presigned_url(
            Method='GET',
            Bucket=bucket,
            Key=object_key,
            Expired=expires
        )
        
        return url
    
    async def get_upload_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """Generate pre-signed upload URL for Tencent COS."""
        client = self._get_cos_client(region)
        
        # Prepare parameters
        expires = (
            extra_options.expired_second
            if extra_options and extra_options.expired_second
            else settings.default_url_expired_second
        )
        
        # Generate pre-signed URL
        url = client.get_presigned_url(
            Method='PUT',
            Bucket=bucket,
            Key=object_key,
            Expired=expires
        )
        
        return url
    
    async def delete_item(
        self,
        bucket: str,
        region: str,
        object_key: str
    ) -> None:
        """Delete object from Tencent COS."""
        client = self._get_cos_client(region)
        client.delete_object(Bucket=bucket, Key=object_key)
