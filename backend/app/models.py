from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

# Video Model Class
class Video(Base):
    __tablename__ = "videos"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    duration = Column(Float)
    size = Column(Float)
    filepath = Column(String, nullable=False)
    upload_time = Column(DateTime(timezone=True), server_default=func.now())
    trimmed_videos = relationship("TrimmedVideo", back_populates="original_video")
    overlays = relationship("Overlay", back_populates="video")
    qualities = relationship("VideoQuality", back_populates="video")

# Trimmed Video Model Class
class TrimmedVideo(Base):
    __tablename__ = "trimmed_videos"

    id = Column(Integer, primary_key=True, index=True)
    original_video_id = Column(Integer, ForeignKey("videos.id"))
    filename = Column(String, nullable=False)
    duration = Column(Float, nullable=False)
    size = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    original_video = relationship("Video", back_populates="trimmed_videos")

# Overlay Model Class
class Overlay(Base):
    __tablename__ = "overlays"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))  # original or trimmed video
    overlay_type = Column(String, nullable=False)  # 'text', 'image', 'video', 'watermark'
    content = Column(String, nullable=False)       # text content or file path for image/video/logo
    position = Column(JSON, nullable=True)         # {"x": 100, "y": 50}
    start_time = Column(Float, nullable=False)     # in seconds
    end_time = Column(Float, nullable=False)       # in seconds
    font_size = Column(Integer, nullable=True)     # only for text
    font_color = Column(String, nullable=True)     # only for text
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow)

    video = relationship("Video", back_populates="overlays")

# Job Model Class
class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    job_type = Column(String)  # 'upload', 'trim', 'overlay'
    status = Column(String, default="pending")  # pending, processing, done, failed
    result_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    meta = Column(JSONB, nullable=True)  # optional metadata like timestamps, overlay info

# Video Quality Model Class
class VideoQuality(Base):
    __tablename__ = "video_qualities"

    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(Integer, ForeignKey("videos.id"))
    quality = Column(String, nullable=False)   # e.g., "1080p", "720p", "480p"
    filepath = Column(String, nullable=False)  # path to encoded file
    size = Column(Float, nullable=True)        # file size in MB
    duration = Column(Float, nullable=True)    # duration in seconds
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship back to Video
    video = relationship("Video", back_populates="qualities")