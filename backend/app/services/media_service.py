import os
import uuid
from typing import Optional, Dict, Any
from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models.media import Media, ErrorLog, ActivityLog
from app.core.config import settings
import httpx


class MediaService:
    """Service for handling media operations"""

    @staticmethod
    async def process_media(file_path: str, media_type: str) -> Dict[str, Any]:
        """Process media file using ffmpeg service"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{settings.ffmpeg_service_url}/process",
                    json={"file_path": file_path, "media_type": media_type},
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    raise HTTPException(
                        status_code=500,
                        detail=f"Media processing failed: {response.text}",
                    )
        except httpx.RequestError as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to connect to media processing service: {str(e)}",
            )

    @staticmethod
    def delete_media_file(file_path: str) -> bool:
        """Delete media file from filesystem"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False

    @staticmethod
    def log_error(
        db: Session,
        user_id: str,
        error_message: str,
        media_id: Optional[str] = None,
        publish_job_id: Optional[str] = None,
        error_code: Optional[str] = None,
        endpoint: Optional[str] = None,
    ):
        """Log error to database"""
        error = ErrorLog(
            id=str(uuid.uuid4()),
            user_id=user_id,
            media_id=media_id,
            publish_job_id=publish_job_id,
            error_code=error_code,
            error_message=error_message,
            endpoint=endpoint,
        )
        db.add(error)
        db.commit()

    @staticmethod
    def log_activity(
        db: Session,
        user_id: str,
        action: str,
        description: str,
        media_id: Optional[str] = None,
        metadata: Optional[str] = None,
    ):
        """Log activity to database"""
        activity = ActivityLog(
            id=str(uuid.uuid4()),
            user_id=user_id,
            action=action,
            description=description,
            media_id=media_id,
            metadata=metadata,
        )
        db.add(activity)
        db.commit()
