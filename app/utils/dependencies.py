"""FastAPI dependencies for dependency injection."""

from typing_extensions import Annotated
from fastapi import Depends, status

from app.config import settings, StorageProvider
from app.services.base import BaseStorageService
from app.utils.exceptions import CommonException, CommonCode


def get_storage_service() -> BaseStorageService:
    """
    Get the appropriate storage service based on configuration.
    
    Returns:
        Storage service instance
        
    Raises:
        CommonException: If provider type is not supported
    """
    provider = settings.storage_provider
    
    if provider == StorageProvider.TENCENT:
        from app.services.tencent_cos import TencentCOSService
        return TencentCOSService()
    elif provider in (StorageProvider.AWS, StorageProvider.HUAWEI):
        # Both AWS and Huawei use S3 protocol
        from app.services.aws_s3 import AWSS3Service
        return AWSS3Service()
    elif provider == StorageProvider.LOCAL:
        from app.services.local_storage import LocalStorageService
        return LocalStorageService()
    else:
        raise CommonException(
            CommonCode.UNKNOWN,
            "INTERNAL_SERVER_ERROR: client type out of enum",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# Type annotation for dependency injection (Legacy style for FastAPI < 0.95)
# Use: service: BaseStorageService = Depends(get_storage_service)
