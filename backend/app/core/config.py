import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/social_media_manager",
    )

    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    # Instagram API
    instagram_client_id: str = os.getenv("INSTAGRAM_CLIENT_ID", "")
    instagram_client_secret: str = os.getenv("INSTAGRAM_CLIENT_SECRET", "")
    instagram_redirect_uri: str = os.getenv(
        "INSTAGRAM_REDIRECT_URI", "http://localhost:8000/auth/callback"
    )

    # Security
    secret_key: str = os.getenv(
        "SECRET_KEY", "your-secret-key-change-this-in-production"
    )
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Services
    ffmpeg_service_url: str = os.getenv("FFMPEG_SERVICE_URL", "http://localhost:8001")

    # File upload
    max_file_size: int = 100 * 1024 * 1024  # 100MB
    upload_dir: str = "uploads"

    class Config:
        case_sensitive = False


settings = Settings()
