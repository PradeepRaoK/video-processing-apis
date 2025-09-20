from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session
from ..utils import get_db, process_overlay_with_job
from .. import models
router = APIRouter()

# API route to apply overlay to a video
@router.post("/apply_overlay/{video_id}")
def apply_overlay(video_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    video = db.query(models.Video).filter(models.Video.id == video_id).first()
    if not video:
        raise HTTPException(status_code=404, detail="Video not found")
    
    job = models.Job(video_id=video.id, job_type="overlay", status="pending")
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_overlay_with_job, video_id, job.id, db)
    return {"message": "Overlay processing started", "job_id": job.id}
