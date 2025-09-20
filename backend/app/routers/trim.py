from fastapi import APIRouter, BackgroundTasks, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..utils import get_db, process_trim_video
import os
router = APIRouter()

# API route to trim videos
@router.post("/trim")
def trim_video(
    background_tasks: BackgroundTasks,
    video_id: int = Form(..., description="ID of the original video"),
    start_time: float = Form(..., description="Start time in seconds"),
    end_time: float = Form(..., description="End time in seconds"),
    db: Session = Depends(get_db),
):
    # Fetch original video
    video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Original video not found")

    original_path = os.path.join("uploads", video.filename)
    if not os.path.exists(original_path):
        raise HTTPException(status_code=404, detail="Original video file missing")

    # Prepare trimmed filename
    trimmed_filename = f"trimmed_{video.id}_{int(start_time)}_{int(end_time)}.mp4"
    trimmed_path = os.path.join("uploads", trimmed_filename)
    
    job = models.Job(video_id=video.id, job_type="trim", status="pending", meta={"start_time": start_time, "end_time": end_time})
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_trim_video, video.id, start_time, end_time, trimmed_path, job.id, db)

    # Return file path for download
    return {"message": "Trim job started", "job_id": job.id}