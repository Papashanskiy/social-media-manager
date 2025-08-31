import os
from celery import Celery
from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "social_media_manager",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks"],
)

# Configure Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    result_expires=3600,
    task_track_started=True,
    task_default_queue="default",
    beat_schedule={
        # Check for scheduled tasks every minute
        "check-scheduled-tasks": {
            "task": "app.tasks.check_scheduled_tasks",
            "schedule": 60.0,  # Run every 60 seconds
        },
    },
)


@celery_app.task
def publish_media_task(job_id: str):
    """Celery task to publish media to Instagram"""
    from app.tasks import publish_media_job

    return publish_media_job(job_id)


@celery_app.task
def check_scheduled_tasks():
    """Celery beat task to check and execute scheduled publishing tasks"""
    from app.tasks import check_and_execute_scheduled_tasks

    return check_and_execute_scheduled_tasks()
