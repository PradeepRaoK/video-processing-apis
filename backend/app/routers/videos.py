from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from .. import models, database
from ..utils import get_db
router = APIRouter()

# API route to list videos with pagination
@router.get("/videos")
def list_videos(
    db: Session = Depends(get_db),
    search: str | None = Query(default=None, description="Search by filename"),
    offset: int = Query(default=1, ge=1, description="Page number (starting from 1)"),
    limit: int = Query(default=10, ge=1, le=100, description="Number of records per page"),
):
    query = db.query(models.Video)

    # Apply search filter if given
    if search:
        query = query.filter(models.Video.filename.ilike(f"%{search}%"))

    # Get total count for pagination
    total = query.count()

    # Calculate actual skip for SQLAlchemy
    skip = (offset - 1) * limit

    # Apply pagination
    videos = query.offset(skip).limit(limit).all()

    return {
        "results": [
            {
                "id": v.id,
                "filename": v.filename,
                "duration": v.duration,
                "size": v.size,
                "upload_time": v.upload_time.isoformat(),
            }
            for v in videos
        ],
        "total": total,
        "page": offset,
        "per_page": limit
    }
