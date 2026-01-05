"""AWS S3 storage service (also compatible with Huawei OBS)."""

from typing import Optional
import boto3
from botocore.exceptions import ClientError

from app.config import settings
from app.models.schemas import ExtraOptions
from app.services.base import BaseStorageService


class AWSS3Service(BaseStorageService):
    """AWS S3 storage service implementation."""
    
    def _get_s3_client(self, region: str):
        """
        Get S3 client for the specified region.
        
        Args:
            region: AWS region
            
        Returns:
            boto3 S3 client
        """
        return boto3.client(
            's3',
            region_name=region,
            aws_access_key_id=settings.access_key,
            aws_secret_access_key=settings.secret_key,
            # SignatureVersion v4 is required for most regions
            config=boto3.session.Config(signature_version='s3v4')
        )
    
    async def _is_exist(
        self,
        s3_client,
        bucket: str,
        object_key: str
    ) -> bool:
        """
        Check if object exists in S3 bucket.
        
        Args:
            s3_client: boto3 S3 client
            bucket: Bucket name
            object_key: Object key
            
        Returns:
            True if object exists, False otherwise
        """
        try:
            s3_client.head_object(Bucket=bucket, Key=object_key)
            return True
        except ClientError:
            return False
    
    async def get_download_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """Generate pre-signed download URL for AWS S3."""
        s3_client = self._get_s3_client(region)
        
        # Prepare parameters
        expires = (
            extra_options.expired_second
            if extra_options and extra_options.expired_second
            else settings.default_url_expired_second
        )
        
        params = {
            'Bucket': bucket,
            'Key': object_key
        }
        
        # Generate pre-signed URL
        url = s3_client.generate_presigned_url(
            ClientMethod='get_object',
            Params=params,
            ExpiresIn=expires
        )
        
        return url
    
    async def get_upload_url(
        self,
        bucket: str,
        region: str,
        object_key: str,
        extra_options: Optional[ExtraOptions] = None
    ) -> str:
        """Generate pre-signed upload URL for AWS S3."""
        s3_client = self._get_s3_client(region)
        
        # Prepare parameters
        expires = (
            extra_options.expired_second
            if extra_options and extra_options.expired_second
            else settings.default_url_expired_second
        )
        
        params = {
            'Bucket': bucket,
            'Key': object_key
        }
        
        # Add content type if specified
        if extra_options and extra_options.request_headers:
            content_type = extra_options.request_headers.get("Content-Type")
            if content_type:
                params['ContentType'] = content_type
        
        # Generate pre-signed URL
        url = s3_client.generate_presigned_url(
            ClientMethod='put_object',
            Params=params,
            ExpiresIn=expires
        )
        
        return url
    
    async def delete_item(
        self,
        bucket: str,
        region: str,
        object_key: str
    ) -> None:
        """Delete object from AWS S3."""
        s3_client = self._get_s3_client(region)
        s3_client.delete_object(Bucket=bucket, Key=object_key)
