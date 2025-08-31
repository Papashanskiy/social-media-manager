import pytest
import os
import tempfile
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient
from app.models.user import User
from app.models.media import Media
from app.core.security import create_access_token


@pytest.fixture
def auth_headers(test_db):
    """Create authenticated user and return auth headers"""
    user = User(
        id="test_user_id", username="test_user", access_token="test_instagram_token"
    )
    test_db.add(user)
    test_db.commit()

    token = create_access_token(data={"sub": user.id})
    return {"Authorization": f"Bearer {token}"}


def test_upload_media_success(client, auth_headers, test_db):
    """Test successful media upload"""
    # Create a temporary test file
    with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_file:
        temp_file.write(b"fake image content")
        temp_file_path = temp_file.name

    try:
        with open(temp_file_path, "rb") as f:
            with patch("app.api.routes.media.settings.upload_dir", "/tmp"):
                with patch("httpx.AsyncClient.post") as mock_post:
                    # Mock ffmpeg service response
                    mock_response = AsyncMock()
                    mock_response.status_code = 200
                    mock_response.json.return_value = {
                        "width": 1080,
                        "height": 1080,
                        "format": "jpg",
                    }
                    mock_post.return_value = mock_response

                    response = client.post(
                        "/media/upload",
                        files={"file": ("test.jpg", f, "image/jpeg")},
                        data={"caption": "Test caption"},
                        headers=auth_headers,
                    )

        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["media_type"] == "image"

        # Check if media was saved to database
        media = test_db.query(Media).filter(Media.id == data["id"]).first()
        assert media is not None
        assert media.caption == "Test caption"

    finally:
        # Clean up temp file
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)


def test_upload_unsupported_file_type(client, auth_headers):
    """Test upload with unsupported file type"""
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as temp_file:
        temp_file.write(b"text content")
        temp_file_path = temp_file.name

    try:
        with open(temp_file_path, "rb") as f:
            response = client.post(
                "/media/upload",
                files={"file": ("test.txt", f, "text/plain")},
                headers=auth_headers,
            )

        assert response.status_code == 400
        assert "Unsupported file type" in response.json()["detail"]

    finally:
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)


def test_preview_media_not_found(client, auth_headers):
    """Test preview for non-existent media"""
    response = client.get("/media/preview/non_existent_id", headers=auth_headers)
    assert response.status_code == 404
    assert "Media not found" in response.json()["detail"]


def test_publish_media_not_processed(client, auth_headers, test_db):
    """Test publishing media that hasn't been processed yet"""
    # Create unprocessed media
    media = Media(
        id="test_media_id",
        user_id="test_user_id",
        filename="test.jpg",
        original_filename="test.jpg",
        file_path="/tmp/test.jpg",
        file_size=1000,
        media_type="image",
        format="jpg",
        is_processed=False,
    )
    test_db.add(media)
    test_db.commit()

    response = client.post(
        "/media/publish", json={"media_id": "test_media_id"}, headers=auth_headers
    )
    assert response.status_code == 400
    assert "Media is still being processed" in response.json()["detail"]
