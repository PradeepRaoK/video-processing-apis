from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from ..utils import get_db
from ..models import VideoQuality
router = APIRouter()
# API route get videos in particular quality
@router.get("/videos/{video_id}/{quality}")
def get_video_quality(video_id: int, quality: str, db: Session = Depends(get_db)):
    video_quality = db.query(VideoQuality).filter_by(video_id=video_id, quality=quality).first()
    if not video_quality:
        return {"error": f"{quality} version not found"}
    return FileResponse(video_quality.filepath, media_type="video/mp4", filename=f"{quality}.mp4")
