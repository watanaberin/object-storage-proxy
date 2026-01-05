"""Configuration management for Storage Proxy application."""

from enum import Enum
from pydantic import BaseSettings, Field


class StorageProvider(str, Enum):
    """Supported storage providers."""
    
    AWS = "aws"
    HUAWEI = "huawei"
    TENCENT = "tencent"
    LOCAL = "local"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"
    
    # Storage Provider Configuration
    storage_provider: StorageProvider = Field(
        default=StorageProvider.TENCENT,
        description="Cloud storage provider to use"
    )
    
    # Access Credentials
    access_key: str = Field(
        default="xxx",
        description="Access key for cloud storage provider"
    )
    secret_key: str = Field(
        default="yyy",
        description="Secret key for cloud storage provider"
    )
    
    # Local Storage Configuration
    local_storage_path: str = Field(
        default="./storage",
        description="Base directory path for local file storage"
    )
    
    # Server Configuration
    port: int = Field(
        default=8000,
        description="Port number for the server"
    )
    
    # Pre-signed URL Settings
    default_url_expired_second: int = Field(
        default=1800,
        description="Default expiration time for pre-signed URLs in seconds"
    )
    
    # Request Limits
    max_upload_requests: int = Field(
        default=50,
        description="Maximum number of batch upload requests"
    )
    max_download_requests: int = Field(
        default=50,
        description="Maximum number of batch download requests"
    )


# Global settings instance
settings = Settings()
