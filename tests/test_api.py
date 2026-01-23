"""API endpoint tests."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.models.schemas import ReqNumLimitType


client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "provider" in data
    assert "version" in data


def test_get_upload_limit():
    """Test get upload request limit endpoint."""
    response = client.get("/api/preSignedUrl/maxLength/upload")
    assert response.status_code == 200
    assert isinstance(response.json(), int)
    assert response.json() > 0


def test_get_download_limit():
    """Test get download request limit endpoint."""
    response = client.get("/api/preSignedUrl/maxLength/download")
    assert response.status_code == 200
    assert isinstance(response.json(), int)
    assert response.json() > 0


def test_get_download_url_missing_params():
    """Test download URL endpoint with missing parameters."""
    response = client.get("/api/preSignedUrl/download")
    assert response.status_code == 422  # Validation error


def test_get_upload_url_missing_params():
    """Test upload URL endpoint with missing parameters."""
    response = client.get("/api/preSignedUrl/upload")
    assert response.status_code == 422  # Validation error


def test_batch_download_empty_list():
    """Test batch download with empty list."""
    response = client.post(
        "/api/preSignedUrl/batchDownload",
        json=[]
    )
    assert response.status_code == 400  # Bad request


def test_batch_upload_empty_list():
    """Test batch upload with empty list."""
    response = client.post(
        "/api/preSignedUrl/batchUpload",
        json=[]
    )
    assert response.status_code == 400  # Bad request


def test_batch_download_valid_structure():
    """Test batch download with valid request structure (may fail without credentials)."""
    request_data = [
        {
            "region": "us-west-1",
            "bucket": "test-bucket",
            "objectKey": "test-file.txt"
        }
    ]
    response = client.post(
        "/api/preSignedUrl/batchDownload",
        json=request_data
    )
    # Response should be 200 even if individual requests fail
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1


def test_batch_upload_valid_structure():
    """Test batch upload with valid request structure (may fail without credentials)."""
    request_data = [
        {
            "region": "us-west-1",
            "bucket": "test-bucket",
            "objectKey": "test-file.txt"
        }
    ]
    response = client.post(
        "/api/preSignedUrl/batchUpload",
        json=request_data
    )
    # Response should be 200 even if individual requests fail
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1


def test_openapi_docs():
    """Test that OpenAPI documentation is accessible."""
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "openapi" in data
    assert "info" in data
    assert "paths" in data


def test_unified_download_missing_params():
    """Test unified download endpoint with missing parameters."""
    response = client.get("/api/storage/download")
    assert response.status_code == 422  # Validation error


def test_unified_upload_missing_params():
    """Test unified upload endpoint with missing parameters."""
    response = client.post("/api/storage/upload")
    assert response.status_code == 422  # Validation error


def test_unified_delete_missing_params():
    """Test unified delete endpoint with missing parameters."""
    response = client.delete("/api/storage/object")
    assert response.status_code == 422  # Validation error
