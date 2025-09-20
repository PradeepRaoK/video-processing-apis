from fastapi import APIRouter, UploadFile, File, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session
import os, shutil
from .. import models, database
from ..utils import process_uploaded_video, get_db
from ..constant import UPLOAD_DIR

router = APIRouter()

# API route to upload videos
@router.post("/upload")
async def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db)):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_location = f"{UPLOAD_DIR}/{file.filename}"
    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    video = models.Video(
        filename=file.filename,
        filepath=file_location
    )
    db.add(video)
    db.commit()
    db.refresh(video)

    job = models.Job(video_id=video.id, job_type="upload", status="pending")
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_uploaded_video, video.id, job.id)

    return {"video_id": video.id, "job_id": job.id}