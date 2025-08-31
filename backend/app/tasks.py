import asyncio
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.user import User
from app.models.media import Media, PublishJob
from app.services.instagram_service import InstagramService
from app.services.media_service import MediaService


def get_db_session():
    """Get database session for Celery tasks"""
    return SessionLocal()


def publish_media_job(job_id: str) -> dict:
    """Celery task to publish media to Instagram"""
    db = get_db_session()
    try:
        # Get the publish job
        job = db.query(PublishJob).filter(PublishJob.id == job_id).first()
        if not job:
            return {"status": "error", "message": "Job not found"}

        # Get user and media
        user = db.query(User).filter(User.id == job.user_id).first()
        media = db.query(Media).filter(Media.id == job.media_id).first()

        if not user or not media:
            job.status = "failed"
            job.error_message = "User or media not found"
            db.commit()
            return {"status": "error", "message": "User or media not found"}

        # Publish to Instagram
        success = asyncio.run(InstagramService.publish_media(user, media, job, db))

        if success:
            return {"status": "success", "job_id": job_id}
        else:
            job.status = "failed"
            job.updated_at = datetime.utcnow()
            db.commit()
            return {"status": "error", "message": "Publishing failed"}

    except Exception as e:
        # Log error and update job status
        if "job" in locals():
            job.status = "failed"
            job.error_message = str(e)
            job.updated_at = datetime.utcnow()
            db.commit()

        return {"status": "error", "message": str(e)}
    finally:
        db.close()


def check_and_execute_scheduled_tasks() -> dict:
    """Check for scheduled tasks that are ready to be executed"""
    db = get_db_session()
    try:
        now = datetime.utcnow()

        # Find pending jobs scheduled for now or earlier
        scheduled_jobs = (
            db.query(PublishJob)
            .filter(PublishJob.status == "pending", PublishJob.scheduled_at <= now)
            .all()
        )

        executed_count = 0
        for job in scheduled_jobs:
            # Update job status to processing
            job.status = "processing"
            job.updated_at = now
            db.commit()

            # Execute the job
            result = publish_media_job(job.id)
            executed_count += 1

            # Log activity
            MediaService.log_activity(
                db,
                job.user_id,
                "scheduled_publish",
                f"Executed scheduled publish job {job.id}",
                job.media_id,
                f'{{"result": "{result["status"]}"}}',
            )

        return {
            "status": "success",
            "executed_count": executed_count,
            "timestamp": now.isoformat(),
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}
    finally:
        db.close()
