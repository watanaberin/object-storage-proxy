"""Pydantic models for request/response validation."""

from enum import Enum
from typing import Optional, Dict
from pydantic import BaseModel, Field, validator


class ReqNumLimitType(str, Enum):
    """Request number limit types."""
    
    UPLOAD = "upload"
    DOWNLOAD = "download"


class ExtraOptions(BaseModel):
    """Extra options for pre-signed URL generation."""
    
    request_headers: Optional[Dict[str, str]] = Field(
        default=None,
        description="Request headers for upload operations"
    )
    response_headers: Optional[Dict[str, str]] = Field(
        default=None,
        description="Response headers for download operations"
    )
    expired_second: Optional[int] = Field(
        default=None,
        ge=1,
        description="Expiration time in seconds"
    )


class PreSignDto(BaseModel):
    """Request model for pre-signed URL generation."""
    
    region: str = Field(
        ...,
        min_length=1,
        description="Storage region"
    )
    bucket: str = Field(
        ...,
        min_length=1,
        description="Bucket name"
    )
    object_key: str = Field(
        ...,
        min_length=1,
        alias="objectKey",
        description="Object key/path"
    )
    expired_second: Optional[int] = Field(
        default=None,
        ge=0,
        alias="expiredSecond",
        description="Expiration time in seconds"
    )
    
    class Config:
        allow_population_by_field_name = True  # Allow both camelCase and snake_case
        arbitrary_types_allowed = True
    
    @validator("region", "bucket", "object_key")
    def validate_not_empty(cls, v: str) -> str:
        """Ensure string fields are not empty."""
        if not v or not v.strip():
            raise ValueError("Field cannot be empty")
        return v


class PreSignResDto(BaseModel):
    """Response model for pre-signed URL generation."""
    
    req_item: PreSignDto = Field(
        ...,
        alias="reqItem",
        description="Original request item"
    )
    status: str = Field(
        ...,
        description="Status of the operation (success/failed)"
    )
    url: Optional[str] = Field(
        default=None,
        description="Generated pre-signed URL if successful"
    )
    
    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True


class ResponseUrl(BaseModel):
    """Internal response model for async operations."""
    
    status: str
    value: Optional[str] = None
