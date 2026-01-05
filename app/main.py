"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import presigned_router
from app.routers.local import router as local_router
from app.utils.exceptions import CommonException, common_exception_handler


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("=" * 50)
    logger.info("Storage Proxy Service Starting")
    logger.info(f"Provider: {settings.storage_provider.value}")
    logger.info(f"Port: {settings.port}")
    if settings.storage_provider.value == "local":
        logger.info(f"Local Storage Path: {settings.local_storage_path}")
    logger.info("=" * 50)
    yield
    # Shutdown
    logger.info("Storage Proxy Service Shutting Down")


# Create FastAPI application
app = FastAPI(
    title="Storage Proxy",
    description="Multi-platform object storage service compatible with AWS S3, Tencent COS, and Local Storage",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Add CORS middleware (configure as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your requirements
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register exception handlers
app.add_exception_handler(CommonException, common_exception_handler)

# Register routers with /api prefix
app.include_router(presigned_router, prefix="/api")
app.include_router(local_router, prefix="/api")


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "provider": settings.storage_provider.value,
        "version": "0.1.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=True
    )
