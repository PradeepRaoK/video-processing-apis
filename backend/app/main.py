from fastapi import FastAPI
from . import models, database
from .routers import upload, trim, overlay, videos, apply_overlay, job_status, job_result, video_quality

app = FastAPI()

# Create tables
models.Base.metadata.create_all(bind=database.engine)

# Include routes for APIs
app.include_router(upload.router, prefix="/api")
app.include_router(videos.router, prefix="/api")
app.include_router(trim.router, prefix="/api")
app.include_router(overlay.router, prefix="/api")
app.include_router(apply_overlay.router, prefix="/api")
app.include_router(job_status.router, prefix="/api")
app.include_router(job_result.router, prefix="/api")
app.include_router(video_quality.router, prefix="/api")