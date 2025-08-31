import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.media import Media, PublishJob, ErrorLog, ActivityLog
from app.services.media_service import MediaService
import httpx


class InstagramService:
    """Service for Instagram API operations"""

    BASE_URL = "https://graph.instagram.com"

    @staticmethod
    async def refresh_token(user: User, db: Session) -> bool:
        """Refresh Instagram access token"""
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{InstagramService.BASE_URL}/refresh_access_token",
                    params={
                        "grant_type": "ig_refresh_token",
                        "access_token": user.access_token,
                    },
                )

                if response.status_code == 200:
                    token_data = response.json()
                    user.access_token = token_data["access_token"]
                    user.token_expires_at = datetime.utcnow() + timedelta(
                        seconds=token_data.get("expires_in", 3600)
                    )
                    db.commit()
                    return True
                else:
                    return False
        except Exception:
            return False

    @staticmethod
    async def publish_media(
        user: User, media: Media, job: PublishJob, db: Session
    ) -> bool:
        """Publish media to Instagram"""
        try:
            # Check if token needs refresh
            if user.token_expires_at and user.token_expires_at <= datetime.utcnow():
                if not await InstagramService.refresh_token(user, db):
                    MediaService.log_error(
                        db,
                        user.id,
                        "Instagram token expired and refresh failed",
                        media.id,
                        job.id,
                        "401",
                        "instagram_publish",
                    )
                    return False

            # Prepare media URL (this would be the actual file URL accessible by Instagram)
            media_url = f"http://backend:8000/uploads/{media.filename}"

            async with httpx.AsyncClient(timeout=60.0) as client:
                # Create media container
                container_response = await client.post(
                    f"{InstagramService.BASE_URL}/me/media",
                    params={
                        (
                            "image_url" if media.media_type == "image" else "video_url"
                        ): media_url,
                        "caption": media.caption or "",
                        "access_token": user.access_token,
                    },
                )

                if container_response.status_code != 200:
                    error_data = container_response.json()
                    MediaService.log_error(
                        db,
                        user.id,
                        f"Failed to create media container: {error_data.get('error', {}).get('message', 'Unknown error')}",
                        media.id,
                        job.id,
                        str(container_response.status_code),
                        "instagram_create_container",
                    )
                    return False

                container_data = container_response.json()
                creation_id = container_data["id"]

                # Publish media container
                publish_response = await client.post(
                    f"{InstagramService.BASE_URL}/me/media_publish",
                    params={
                        "creation_id": creation_id,
                        "access_token": user.access_token,
                    },
                )

                if publish_response.status_code != 200:
                    error_data = publish_response.json()
                    MediaService.log_error(
                        db,
                        user.id,
                        f"Failed to publish media: {error_data.get('error', {}).get('message', 'Unknown error')}",
                        media.id,
                        job.id,
                        str(publish_response.status_code),
                        "instagram_publish",
                    )
                    return False

                publish_data = publish_response.json()

                # Update job with Instagram media ID
                job.instagram_media_id = publish_data["id"]
                job.status = "completed"
                job.updated_at = datetime.utcnow()

                # Log successful activity
                MediaService.log_activity(
                    db,
                    user.id,
                    "published",
                    f"Successfully published {media.media_type}: {media.original_filename}",
                    media.id,
                    f'{{"instagram_media_id": "{publish_data["id"]}"}}',
                )

                # Delete the local file after successful publishing
                MediaService.delete_media_file(media.file_path)

                db.commit()
                return True

        except Exception as e:
            MediaService.log_error(
                db,
                user.id,
                f"Publishing error: {str(e)}",
                media.id,
                job.id,
                "500",
                "instagram_publish",
            )
            return False

    @staticmethod
    async def get_user_media(user: User, db: Session) -> List[Dict[str, Any]]:
        """Fetch user's media from Instagram"""
        try:
            # Check if token needs refresh
            if user.token_expires_at and user.token_expires_at <= datetime.utcnow():
                if not await InstagramService.refresh_token(user, db):
                    return []

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{InstagramService.BASE_URL}/me/media",
                    params={
                        "fields": "id,media_type,media_url,permalink,thumbnail_url,timestamp,caption",
                        "access_token": user.access_token,
                    },
                )

                if response.status_code == 200:
                    data = response.json()
                    return data.get("data", [])
                else:
                    return []
        except Exception:
            return []
