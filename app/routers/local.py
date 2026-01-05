"""Router for local storage direct file operations."""

from pathlib import Path
from fastapi import APIRouter, UploadFile, File, status, Response
from fastapi.responses import FileResponse

from app.config import settings, StorageProvider
from app.utils.exceptions import CommonException, CommonCode
from app.services.local_storage import LocalStorageService

router = APIRouter(prefix="/local", tags=["Local Storage"])


def _check_local_storage():
    """Verify that local storage provider is configured."""
    if settings.storage_provider != StorageProvider.LOCAL:
        raise CommonException(
            CommonCode.UNKNOWN,
            "Local storage endpoints are only available when STORAGE_PROVIDER=local",
            status.HTTP_400_BAD_REQUEST
        )


@router.post("/upload/{bucket}/{region}/{object_key:path}")
async def upload_file(
    bucket: str,
    region: str,
    object_key: str,
    file: UploadFile = File(...)
):
    """
    Directly upload a file to local storage.
    
    This endpoint is only available when using LOCAL storage provider.
    """
    _check_local_storage()
    
    service = LocalStorageService()
    file_path = service.get_file_path(bucket, region, object_key)
    
    # Ensure directory exists
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        # Write file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        return {
            "status": "success",
            "message": "File uploaded successfully",
            "bucket": bucket,
            "region": region,
            "object_key": object_key,
            "path": str(file_path)
        }
    except Exception as e:
        raise CommonException(
            CommonCode.UNKNOWN,
            f"Failed to upload file: {str(e)}",
            status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@router.get("/download/{bucket}/{region}/{object_key:path}")
async def download_file(
    bucket: str,
    region: str,
    object_key: str
):
    """
    Directly download a file from local storage.
    
    This endpoint is only available when using LOCAL storage provider.
    """
    _check_local_storage()
    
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


@router.delete("/delete/{bucket}/{region}/{object_key:path}")
async def delete_file(
    bucket: str,
    region: str,
    object_key: str
):
    """
    Delete a file from local storage.
    
    This endpoint is only available when using LOCAL storage provider.
    """
    _check_local_storage()
    
    service = LocalStorageService()
    await service.delete_item(bucket, region, object_key)
    
    return {
        "status": "success",
        "message": "File deleted successfully",
        "bucket": bucket,
        "region": region,
        "object_key": object_key
    }
