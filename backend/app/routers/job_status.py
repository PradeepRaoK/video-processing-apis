from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..utils import get_db
from .. import models
router = APIRouter()
# API route to get job status
@router.get("/status/{job_id}")
def job_status(job_id: int, db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {"job_id": job.id, "status": job.status, "result_path": job.result_path}