import uuid
import os
import json
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.config import settings
from app.core.security import get_current_user
from app.models.user import User
from app.models.media import Media, PublishJob, ErrorLog, ActivityLog
from app.services.media_service import MediaService
from app.services.instagram_service import InstagramService
from app.celery_app import publish_media_task
import httpx

router = APIRouter()


@router.post("/upload")
async def upload_media(
    file: UploadFile = File(...),
    caption: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload media file and process it"""
    # Validate file type
    allowed_types = ["image/jpeg", "image/png", "video/mp4", "video/quicktime"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Unsupported file type")

    # Validate file size
    content = await file.read()
    if len(content) > settings.max_file_size:
        raise HTTPException(status_code=400, detail="File too large")

    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_extension = file.filename.split(".")[-1] if "." in file.filename else ""
    filename = f"{file_id}.{file_extension}"
    file_path = os.path.join(settings.upload_dir, filename)

    # Save file
    os.makedirs(settings.upload_dir, exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(content)

    # Determine media type
    media_type = "image" if file.content_type.startswith("image/") else "video"

    # Create media record
    media = Media(
        id=file_id,
        user_id=current_user.id,
        filename=filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        media_type=media_type,
        format=file_extension,
        caption=caption,
    )
    db.add(media)

    # Log activity
    activity = ActivityLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="upload",
        description=f"Uploaded {media_type}: {file.filename}",
        media_id=file_id,
    )
    db.add(activity)
    db.commit()

    # Process media with ffmpeg service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.ffmpeg_service_url}/process",
                json={"file_path": file_path, "media_type": media_type},
            )

            if response.status_code == 200:
                processed_data = response.json()
                # Update media with processed information
                media.width = processed_data.get("width")
                media.height = processed_data.get("height")
                media.duration = processed_data.get("duration")
                media.is_processed = True
                db.commit()
            else:
                # Log processing error but don't fail the upload
                error = ErrorLog(
                    id=str(uuid.uuid4()),
                    user_id=current_user.id,
                    media_id=file_id,
                    error_message=f"Media processing failed: {response.text}",
                    endpoint="/media/upload",
                )
                db.add(error)
                db.commit()

    except Exception as e:
        # Log processing error but don't fail the upload
        error = ErrorLog(
            id=str(uuid.uuid4()),
            user_id=current_user.id,
            media_id=file_id,
            error_message=f"Media processing error: {str(e)}",
            endpoint="/media/upload",
        )
        db.add(error)
        db.commit()

    return {
        "id": media.id,
        "filename": media.filename,
        "media_type": media.media_type,
        "file_size": media.file_size,
        "is_processed": media.is_processed,
        "created_at": media.created_at,
    }


@router.get("/preview/{media_id}")
async def preview_media(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get media preview information"""
    media = (
        db.query(Media)
        .filter(Media.id == media_id, Media.user_id == current_user.id)
        .first()
    )

    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    return {
        "id": media.id,
        "filename": media.filename,
        "original_filename": media.original_filename,
        "media_type": media.media_type,
        "format": media.format,
        "width": media.width,
        "height": media.height,
        "duration": media.duration,
        "caption": media.caption,
        "file_size": media.file_size,
        "is_processed": media.is_processed,
        "file_url": f"/uploads/{media.filename}",
        "created_at": media.created_at,
    }


@router.post("/publish")
async def publish_media(
    media_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Publish media immediately to Instagram"""
    media = (
        db.query(Media)
        .filter(Media.id == media_id, Media.user_id == current_user.id)
        .first()
    )

    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    if not media.is_processed:
        raise HTTPException(status_code=400, detail="Media is still being processed")

    # Create publish job
    job = PublishJob(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        media_id=media_id,
        status="processing",
    )
    db.add(job)
    db.commit()

    # Trigger immediate publishing task
    publish_media_task.delay(job.id)

    # Log activity
    activity = ActivityLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="publish",
        description=f"Started publishing {media.media_type}: {media.original_filename}",
        media_id=media_id,
    )
    db.add(activity)
    db.commit()

    return {"message": "Publishing started", "job_id": job.id}


@router.post("/schedule")
async def schedule_media(
    media_id: str,
    scheduled_at: datetime,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Schedule media for publishing at specific datetime"""
    media = (
        db.query(Media)
        .filter(Media.id == media_id, Media.user_id == current_user.id)
        .first()
    )

    if not media:
        raise HTTPException(status_code=404, detail="Media not found")

    if not media.is_processed:
        raise HTTPException(status_code=400, detail="Media is still being processed")

    # If scheduled time is in the past, publish immediately
    if scheduled_at <= datetime.utcnow():
        return await publish_media(media_id, current_user, db)

    # Create scheduled publish job
    job = PublishJob(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        media_id=media_id,
        scheduled_at=scheduled_at,
        status="pending",
    )
    db.add(job)

    # Log activity
    activity = ActivityLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="schedule",
        description=f"Scheduled {media.media_type} for {scheduled_at.isoformat()}",
        media_id=media_id,
    )
    db.add(activity)
    db.commit()

    # Schedule Celery task
    publish_media_task.apply_async(args=[job.id], eta=scheduled_at)

    return {
        "message": "Media scheduled for publishing",
        "job_id": job.id,
        "scheduled_at": scheduled_at,
    }


@router.get("/published")
async def get_published_posts(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Fetch list of user's published posts"""
    # Get completed publish jobs
    jobs = (
        db.query(PublishJob)
        .filter(PublishJob.user_id == current_user.id, PublishJob.status == "completed")
        .order_by(PublishJob.updated_at.desc())
        .all()
    )

    published_posts = []
    for job in jobs:
        media = db.query(Media).filter(Media.id == job.media_id).first()
        if media:
            published_posts.append(
                {
                    "id": job.id,
                    "media_id": media.id,
                    "instagram_media_id": job.instagram_media_id,
                    "original_filename": media.original_filename,
                    "media_type": media.media_type,
                    "caption": media.caption,
                    "published_at": job.updated_at,
                    "scheduled_at": job.scheduled_at,
                }
            )

    return {"published_posts": published_posts}


@router.get("/errors")
async def get_publishing_errors(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Fetch list of publishing errors for the user"""
    errors = (
        db.query(ErrorLog)
        .filter(ErrorLog.user_id == current_user.id)
        .order_by(ErrorLog.created_at.desc())
        .limit(50)
        .all()
    )

    error_list = []
    for error in errors:
        media = None
        if error.media_id:
            media = db.query(Media).filter(Media.id == error.media_id).first()

        error_list.append(
            {
                "id": error.id,
                "error_code": error.error_code,
                "error_message": error.error_message,
                "endpoint": error.endpoint,
                "created_at": error.created_at,
                "media": (
                    {
                        "id": media.id,
                        "original_filename": media.original_filename,
                        "media_type": media.media_type,
                    }
                    if media
                    else None
                ),
            }
        )

    return {"errors": error_list}


@router.get("/activities")
async def get_activity_log(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    """Get user's activity log"""
    activities = (
        db.query(ActivityLog)
        .filter(ActivityLog.user_id == current_user.id)
        .order_by(ActivityLog.created_at.desc())
        .limit(100)
        .all()
    )

    activity_list = []
    for activity in activities:
        media = None
        if activity.media_id:
            media = db.query(Media).filter(Media.id == activity.media_id).first()

        activity_list.append(
            {
                "id": activity.id,
                "action": activity.action,
                "description": activity.description,
                "created_at": activity.created_at,
                "media": (
                    {
                        "id": media.id,
                        "original_filename": media.original_filename,
                        "media_type": media.media_type,
                    }
                    if media
                    else None
                ),
                "metadata": (
                    json.loads(activity.metadata) if activity.metadata else None
                ),
            }
        )

    return {"activities": activity_list}


@router.post("/retry/{job_id}")
async def retry_failed_publish(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retry a failed publish job"""
    job = (
        db.query(PublishJob)
        .filter(
            PublishJob.id == job_id,
            PublishJob.user_id == current_user.id,
            PublishJob.status == "failed",
        )
        .first()
    )

    if not job:
        raise HTTPException(status_code=404, detail="Failed job not found")

    # Reset job status
    job.status = "processing"
    job.retry_count += 1
    job.updated_at = datetime.utcnow()
    db.commit()

    # Trigger publishing task
    publish_media_task.delay(job.id)

    # Log activity
    activity = ActivityLog(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        action="retry",
        description=f"Retrying failed publish job {job_id}",
        media_id=job.media_id,
    )
    db.add(activity)
    db.commit()

    return {"message": "Retry initiated", "job_id": job.id}
