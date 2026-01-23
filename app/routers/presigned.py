"""Pre-signed URL router endpoints."""

from pathlib import Path
from typing import List
import asyncio
from fastapi import APIRouter, Query, Body, status, Depends, UploadFile, File
from fastapi.responses import Response, FileResponse, RedirectResponse

from app.config import settings, StorageProvider
from app.models.schemas import PreSignDto, PreSignResDto, ReqNumLimitType, ExtraOptions
from app.services.base import BaseStorageService
from app.services.local_storage import LocalStorageService
from app.utils.dependencies import get_storage_service
from app.utils.exceptions import CommonException, CommonCode


router = APIRouter()


@router.get(
    "/preSignedUrl/maxLength/{type}",
    response_model=int,
    summary="Get batch request limit",
    description="Get the maximum number of batch requests allowed for upload or download operations"
)
async def get_req_num_limit(
    type: ReqNumLimitType
) -> int:
    """
    Get the maximum number of batch requests allowed.
    
    Args:
        type: Type of request (upload/download)
        
    Returns:
        Maximum number of requests allowed
    """
    if type == ReqNumLimitType.UPLOAD:
        return settings.max_upload_requests
    else:
        return settings.max_download_requests


@router.get(
    "/preSignedUrl/download",
    response_model=str,
    summary="Get download pre-signed URL",
    description="Generate a pre-signed URL for downloading a single object"
)
async def get_download_url(
    storage_service: BaseStorageService = Depends(get_storage_service),
    region: str = Query(..., description="Storage region"),
    bucket: str = Query(..., description="Bucket name"),
    object_key: str = Query(..., alias="objectKey", description="Object key/path"),
    expired_second: int = Query(
        default=None,
        alias="expiredSecond",
        description="Expiration time in seconds"
    )
) -> str:
    """
    Generate a pre-signed URL for downloading an object.
    
    Args:
        storage_service: Storage service dependency
        region: Storage region
        bucket: Bucket name
        object_key: Object key/path
        expired_second: Optional expiration time
        
    Returns:
        Pre-signed download URL
    """
    extra_options = None
    if expired_second is not None:
        extra_options = ExtraOptions(expired_second=expired_second)
    
    url = await storage_service.get_download_url(
        bucket=bucket,
        region=region,
        object_key=object_key,
        extra_options=extra_options
    )
    return url


@router.post(
    "/preSignedUrl/batchDownload",
    response_model=List[PreSignResDto],
    summary="Batch get download pre-signed URLs",
    description="Generate pre-signed URLs for downloading multiple objects"
)
async def batch_get_download_url(
    storage_service: BaseStorageService = Depends(get_storage_service),
    data: List[PreSignDto] = Body(
        ...,
        description=f"List of objects to generate download URLs (max {settings.max_download_requests})"
    )
) -> List[PreSignResDto]:
    """
    Generate pre-signed URLs for downloading multiple objects.
    
    Args:
        storage_service: Storage service dependency
        data: List of pre-sign requests
        
    Returns:
        List of pre-signed URL responses
        
    Raises:
        CommonException: If request count exceeds limit
    """
    # Validate request count
    if len(data) > settings.max_download_requests:
        raise CommonException(
            CommonCode.MAX_LEN_LIMIT,
            f"Request count exceeds maximum limit of {settings.max_download_requests}",
            status.HTTP_400_BAD_REQUEST
        )
    
    if len(data) == 0:
        raise CommonException(
            CommonCode.MIN_LEN_LIMIT,
            "Request list cannot be empty",
            status.HTTP_400_BAD_REQUEST
        )
    
    # Process requests asynchronously
    async def process_request(item: PreSignDto) -> PreSignResDto:
        try:
            extra_options = None
            if item.expired_second is not None:
                extra_options = ExtraOptions(expired_second=item.expired_second)
            
            url = await storage_service.get_download_url(
                bucket=item.bucket,
                region=item.region,
                object_key=item.object_key,
                extra_options=extra_options
            )
            return PreSignResDto(
                req_item=item,
                status="success",
                url=url
            )
        except Exception:
            return PreSignResDto(
                req_item=item,
                status="failed",
                url=None
            )
    
    results = await asyncio.gather(*[process_request(item) for item in data])
    return list(results)


@router.get(
    "/preSignedUrl/upload",
    response_model=str,
    summary="Get upload pre-signed URL",
    description="Generate a pre-signed URL for uploading a single object"
)
async def get_upload_url(
    storage_service: BaseStorageService = Depends(get_storage_service),
    region: str = Query(..., description="Storage region"),
    bucket: str = Query(..., description="Bucket name"),
    object_key: str = Query(..., alias="objectKey", description="Object key/path"),
    expired_second: int = Query(
        default=None,
        alias="expiredSecond",
        description="Expiration time in seconds"
    )
) -> str:
    """
    Generate a pre-signed URL for uploading an object.
    
    Args:
        storage_service: Storage service dependency
        region: Storage region
        bucket: Bucket name
        object_key: Object key/path
        expired_second: Optional expiration time
        
    Returns:
        Pre-signed upload URL
    """
    extra_options = None
    if expired_second is not None:
        extra_options = ExtraOptions(expired_second=expired_second)
    
    url = await storage_service.get_upload_url(
        bucket=bucket,
        region=region,
        object_key=object_key,
        extra_options=extra_options
    )
    return url


@router.post(
    "/preSignedUrl/batchUpload",
    response_model=List[PreSignResDto],
    summary="Batch get upload pre-signed URLs",
    description="Generate pre-signed URLs for uploading multiple objects"
)
async def batch_get_upload_url(
    storage_service: BaseStorageService = Depends(get_storage_service),
    data: List[PreSignDto] = Body(
        ...,
        description=f"List of objects to generate upload URLs (max {settings.max_upload_requests})"
    )
) -> List[PreSignResDto]:
    """
    Generate pre-signed URLs for uploading multiple objects.
    
    Args:
        storage_service: Storage service dependency
        data: List of pre-sign requests
        
    Returns:
        List of pre-signed URL responses
        
    Raises:
        CommonException: If request count exceeds limit
    """
    # Validate request count
    if len(data) > settings.max_upload_requests:
        raise CommonException(
            CommonCode.MAX_LEN_LIMIT,
            f"Request count exceeds maximum limit of {settings.max_upload_requests}",
            status.HTTP_400_BAD_REQUEST
        )
    
    if len(data) == 0:
        raise CommonException(
            CommonCode.MIN_LEN_LIMIT,
            "Request list cannot be empty",
            status.HTTP_400_BAD_REQUEST
        )
    
    # Process requests asynchronously
    async def process_request(item: PreSignDto) -> PreSignResDto:
        try:
            extra_options = None
            if item.expired_second is not None:
                extra_options = ExtraOptions(expired_second=item.expired_second)
            
            url = await storage_service.get_upload_url(
                bucket=item.bucket,
                region=item.region,
                object_key=item.object_key,
                extra_options=extra_options
            )
            return PreSignResDto(
                req_item=item,
                status="success",
                url=url
            )
        except Exception:
            return PreSignResDto(
                req_item=item,
                status="failed",
                url=None
            )
    
    results = await asyncio.gather(*[process_request(item) for item in data])
    return list(results)


@router.delete(
    "/storage/object",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete object",
    description="Delete an object from storage"
)
async def delete_object(
    storage_service: BaseStorageService = Depends(get_storage_service),
    region: str = Query(..., description="Storage region"),
    bucket: str = Query(..., description="Bucket name"),
    object_key: str = Query(..., alias="objectKey", description="Object key/path")
) -> Response:
    """
    Delete an object from storage.

    Args:
        storage_service: Storage service dependency
        region: Storage region
        bucket: Bucket name
        object_key: Object key/path

    Returns:
        Empty response with 204 status
    """
    await storage_service.delete_item(
        bucket=bucket,
        region=region,
        object_key=object_key
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/storage/download",
    summary="Download object",
    description="Download an object directly. For local storage, streams the file. For cloud storage, redirects to pre-signed URL."
)
async def download_object(
    storage_service: BaseStorageService = Depends(get_storage_service),
    region: str = Query(..., description="Storage region"),
    bucket: str = Query(..., description="Bucket name"),
    object_key: str = Query(..., alias="objectKey", description="Object key/path"),
    expired_second: int = Query(
        default=None,
        alias="expiredSecond",
        description="Expiration time in seconds (for cloud storage)"
    )
):
    """
    Download an object from storage.

    For local storage: Streams the file directly.
    For cloud storage: Redirects to a pre-signed URL.

    Args:
        storage_service: Storage service dependency
        region: Storage region
        bucket: Bucket name
        object_key: Object key/path
        expired_second: Optional expiration time (cloud only)

    Returns:
        FileResponse for local, RedirectResponse for cloud
    """
    if settings.storage_provider == StorageProvider.LOCAL:
        # Local storage: stream file directly
        service = LocalStorageService()
        file_path = service.get_file_path(bucket, region, object_key)

        if not file_path.exists():
            raise CommonException(
                CommonCode.NOT_FOUND,
                f"File not found: {object_key}",
                status.HTTP_404_NOT_FOUND
            )

        return FileResponse(
            path=file_path,
            filename=Path(object_key).name,
            media_type="application/octet-stream"
        )
    else:
        # Cloud storage: redirect to pre-signed URL
        extra_options = None
        if expired_second is not None:
            extra_options = ExtraOptions(expired_second=expired_second)

        url = await storage_service.get_download_url(
            bucket=bucket,
            region=region,
            object_key=object_key,
            extra_options=extra_options
        )
        return RedirectResponse(url=url, status_code=status.HTTP_302_FOUND)


@router.post(
    "/storage/upload",
    summary="Upload object",
    description="Upload an object directly. Works for both local and cloud storage."
)
async def upload_object(
    storage_service: BaseStorageService = Depends(get_storage_service),
    region: str = Query(..., description="Storage region"),
    bucket: str = Query(..., description="Bucket name"),
    object_key: str = Query(..., alias="objectKey", description="Object key/path"),
    file: UploadFile = File(..., description="File to upload")
):
    """
    Upload an object to storage.

    For local storage: Saves the file directly.
    For cloud storage: Gets pre-signed URL, uploads file, returns result.

    Args:
        storage_service: Storage service dependency
        region: Storage region
        bucket: Bucket name
        object_key: Object key/path
        file: File to upload

    Returns:
        Upload result with status and object info
    """
    if settings.storage_provider == StorageProvider.LOCAL:
        # Local storage: save file directly
        service = LocalStorageService()
        file_path = service.get_file_path(bucket, region, object_key)

        # Ensure directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            raw_content = await file.read()
            # UploadFile.read() always returns bytes, but type hint says bytes | str
            content: bytes
            if isinstance(raw_content, bytes):
                content = raw_content
            else:
                content = raw_content.encode()
            with open(file_path, "wb") as f:
                f.write(content)

            return {
                "status": "success",
                "message": "File uploaded successfully",
                "bucket": bucket,
                "region": region,
                "object_key": object_key
            }
        except Exception as e:
            raise CommonException(
                CommonCode.UNKNOWN,
                f"Failed to upload file: {str(e)}",
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    else:
        # Cloud storage: get pre-signed URL and upload
        import httpx

        url = await storage_service.get_upload_url(
            bucket=bucket,
            region=region,
            object_key=object_key
        )

        try:
            raw_content = await file.read()
            # UploadFile.read() always returns bytes, but type hint says bytes | str
            content: bytes
            if isinstance(raw_content, bytes):
                content = raw_content
            else:
                content = raw_content.encode()
            content_type = file.content_type or "application/octet-stream"

            async with httpx.AsyncClient() as client:
                response = await client.put(
                    url,
                    content=content,
                    headers={"Content-Type": content_type},
                    timeout=300.0
                )
                response.raise_for_status()

            return {
                "status": "success",
                "message": "File uploaded successfully",
                "bucket": bucket,
                "region": region,
                "object_key": object_key
            }
        except httpx.HTTPStatusError as e:
            raise CommonException(
                CommonCode.UNKNOWN,
                f"Failed to upload file to cloud storage: {e.response.status_code}",
                status.HTTP_502_BAD_GATEWAY
            )
        except Exception as e:
            raise CommonException(
                CommonCode.UNKNOWN,
                f"Failed to upload file: {str(e)}",
                status.HTTP_500_INTERNAL_SERVER_ERROR
            )
