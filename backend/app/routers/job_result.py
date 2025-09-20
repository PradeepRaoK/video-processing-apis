from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..utils import get_db
from .. import models
router = APIRouter()

# API route to get Job result video
@router.get("/result/{job_id}")
def download_result(job_id: int, db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != "done" or not job.result_path:
        raise HTTPException(status_code=400, detail="Job not finished yet")
    return FileResponse(job.result_path)