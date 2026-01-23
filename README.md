# Storage Proxy

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/license-UNLICENSED-red.svg)](LICENSE)

A multi-platform object storage proxy service built with FastAPI. Provides a unified API interface for multiple cloud storage providers including AWS S3, and Tencent Cloud COS.

## Features

- **Unified API**: Single API interface for multiple cloud storage platforms
- **Pre-signed URLs**: Generate secure, time-limited URLs for upload and download operations
- **Batch Operations**: Support for batch URL generation to improve efficiency
- **Multi-Provider Support**: 
  - AWS S3
  - Tencent Cloud COS
  - Huawei Cloud OBS (via S3 compatibility)
  - Local Filesystem Storage (self-hosted)
- **Docker Ready**: Easy deployment with Docker and Docker Compose
- **Auto-generated Documentation**: Interactive API documentation with Swagger UI
- **High Performance**: Built on FastAPI for async/await support and high throughput
- **Self-Hosted Option**: Use local directory storage for complete data control

## Supported Cloud Storage Platforms

| Provider | Status | SDK | Notes |
|----------|--------|-----|-------|
| AWS S3 | ✅ Supported | boto3 | Full cloud integration |
| Tencent Cloud COS | ✅ Supported | cos-python-sdk-v5 | Full cloud integration |
| Huawei Cloud OBS | ✅ Supported | boto3 (S3 compatible) | Full cloud integration |
| **Local Filesystem** | ✅ Supported | Native Python | Self-hosted, Docker volume support |

## Requirements

- Python 3.11+
- Docker (optional, for containerized deployment)

## Installation

### Local Development

1. **Clone the repository**:
   ```bash
   cd storage-proxy
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your cloud storage credentials
   ```

5. **Run the application**:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

6. **Access the API documentation**:
   - Swagger UI: http://localhost:8000/api/docs
   - ReDoc: http://localhost:8000/api/redoc

## Configuration

Create a `.env` file in the project root with the following variables:

```bash
# Storage Provider (ali, aws, tencent, huawei)
STORAGE_PROVIDER=tencent

# Access Credentials
ACCESS_KEY=your_access_key_here
SECRET_KEY=your_secret_key_here

# Server Configuration
PORT=8000

# Pre-signed URL Settings
DEFAULT_URL_EXPIRED_SECOND=1800

# Request Limits
MAX_UPLOAD_REQUESTS=50
MAX_DOWNLOAD_REQUESTS=50
```

### Provider-Specific Configuration

#### AWS S3 / Huawei Cloud OBS
```bash
STORAGE_PROVIDER=aws
ACCESS_KEY=your_aws_access_key_id
SECRET_KEY=your_aws_secret_access_key
```

#### Tencent Cloud COS
```bash
STORAGE_PROVIDER=tencent
ACCESS_KEY=your_tencent_secret_id
SECRET_KEY=your_tencent_secret_key
```

#### Local Filesystem Storage
```bash
STORAGE_PROVIDER=local
# Access credentials not required for local storage
ACCESS_KEY=xxx
SECRET_KEY=yyy

# Local storage path
LOCAL_STORAGE_PATH=./storage  # For local development
# LOCAL_STORAGE_PATH=/app/storage  # For Docker deployment
```

**Note**: When using local storage:
- Access credentials (ACCESS_KEY/SECRET_KEY) are not required but must be present in the config
- Files are stored in `{LOCAL_STORAGE_PATH}/{bucket}/{region}/{objectKey}` structure
- In Docker, use volume mounting to persist data (see Docker Deployment section)

## Docker Deployment

### Building the Docker Image

```bash
# Build the image
docker build -t storage-proxy:latest .
```

### Running with Docker

#### Cloud Storage Providers
```bash
# Run the container with cloud storage
docker run -d \
  --name storage-proxy \
  -p 8000:8000 \
  -e STORAGE_PROVIDER=tencent \
  -e ACCESS_KEY=your_access_key \
  -e SECRET_KEY=your_secret_key \
  storage-proxy:latest
```

#### Local Storage with Volume Mount
```bash
# Run the container with local storage
docker run -d \
  --name storage-proxy \
  -p 8000:8000 \
  -v $(pwd)/storage:/app/storage \
  -e STORAGE_PROVIDER=local \
  -e LOCAL_STORAGE_PATH=/app/storage \
  -e ACCESS_KEY=xxx \
  -e SECRET_KEY=yyy \
  storage-proxy:latest
```

**Important**: For local storage in Docker:
- Always mount a volume to persist data: `-v /host/path:/app/storage`
- Set `LOCAL_STORAGE_PATH=/app/storage` to match the container path
- The storage directory structure will be: `/app/storage/{bucket}/{region}/{objectKey}`

### Running with Docker Compose

1. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

2. **Start the service**:
   ```bash
   docker-compose up -d
   ```

3. **View logs**:
   ```bash
   docker-compose logs -f
   ```

4. **Stop the service**:
   ```bash
   docker-compose down
   ```

## API Documentation

The service provides a RESTful API with the following main capabilities:

- **Health Check**: Service status monitoring
- **Pre-signed URLs**: Generate secure, time-limited URLs for upload and download operations (single and batch)
- **Storage Operations**: Delete objects from storage
- **Local Storage**: Direct file upload/download when using local filesystem provider

For detailed API documentation and interactive testing, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc


## License

UNLICENSED - Private use only

## Version

Current version: 0.1.0
