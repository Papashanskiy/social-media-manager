import pytest
from unittest.mock import patch, AsyncMock
from app.models.user import User


def test_login_redirect(client):
    """Test login endpoint redirects to Instagram OAuth"""
    with patch("app.core.config.settings.instagram_client_id", "test_client_id"):
        with patch("app.core.config.settings.instagram_client_secret", "test_secret"):
            response = client.get("/auth/login", allow_redirects=False)
            assert response.status_code in [302, 307]  # Redirect status codes


def test_login_without_credentials(client):
    """Test login fails without Instagram credentials"""
    with patch("app.core.config.settings.instagram_client_id", ""):
        response = client.get("/auth/login")
        assert response.status_code == 500
        assert "Instagram API credentials not configured" in response.json()["detail"]


@patch("app.api.routes.auth.oauth.instagram.authorize_access_token")
@patch("httpx.AsyncClient.get")
def test_auth_callback_new_user(mock_get, mock_token, client, test_db):
    """Test OAuth callback with new user"""
    # Mock OAuth token response
    mock_token.return_value = {"access_token": "test_access_token", "expires_in": 3600}

    # Mock Instagram user info response
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": "test_user_id", "username": "test_user"}
    mock_get.return_value = mock_response

    response = client.get("/auth/callback", allow_redirects=False)
    assert response.status_code in [302, 307]  # Redirect status codes

    # Check if user was created in database
    user = test_db.query(User).filter(User.id == "test_user_id").first()
    assert user is not None
    assert user.username == "test_user"
