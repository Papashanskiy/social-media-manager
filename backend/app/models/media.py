from sqlalchemy import (
    Column,
    String,
    DateTime,
    Integer,
    Float,
    Boolean,
    Text,
    ForeignKey,
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Media(Base):
    __tablename__ = "media"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    media_type = Column(String, nullable=False)  # image, video, story
    format = Column(String, nullable=False)  # jpg, png, mp4, etc.
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    duration = Column(Float, nullable=True)  # for videos in seconds
    caption = Column(Text, nullable=True)
    is_processed = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User")


class PublishJob(Base):
    __tablename__ = "publish_jobs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    media_id = Column(String, ForeignKey("media.id"), nullable=False)
    scheduled_at = Column(DateTime, nullable=True)
    status = Column(
        String, default="pending"
    )  # pending, processing, completed, failed, cancelled
    instagram_media_id = Column(
        String, nullable=True
    )  # ID from Instagram after publishing
    error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user = relationship("User")
    media = relationship("Media")


class ErrorLog(Base):
    __tablename__ = "error_logs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    media_id = Column(String, ForeignKey("media.id"), nullable=True)
    publish_job_id = Column(String, ForeignKey("publish_jobs.id"), nullable=True)
    error_code = Column(String, nullable=True)
    error_message = Column(Text, nullable=False)
    endpoint = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    user = relationship("User")
    media = relationship("Media")
    publish_job = relationship("PublishJob")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    action = Column(String, nullable=False)  # upload, schedule, publish, error, etc.
    description = Column(Text, nullable=False)
    media_id = Column(String, ForeignKey("media.id"), nullable=True)
    metadata = Column(Text, nullable=True)  # JSON string for additional data
    created_at = Column(DateTime, server_default=func.now())

    # Relationships
    user = relationship("User")
    media = relationship("Media")
