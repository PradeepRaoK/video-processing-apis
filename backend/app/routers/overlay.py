from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models
from ..utils import get_db
from ..constant import UPLOAD_DIR
import os, shutil, json
from datetime import datetime

router = APIRouter()

@router.post("/overlay")
async def create_overlay(
    video_id: int = Form(...),
    overlay_type: str = Form(...),        # 'text', 'image', 'video', 'watermark'
    content_text: str = Form(None),       # text content for text overlay
    file: UploadFile = File(None),        # file for image/video/watermark
    position: str = Form(None),           # json string like '{"x":100,"y":50}'
    start_time: float = Form(...),
    end_time: float = Form(...),
    font_size: int = Form(None),
    font_color: str = Form(None),
    db: Session = Depends(get_db)
):
    # Validate overlay type
    overlay_type = overlay_type.lower()
    if overlay_type not in ["text", "image", "video", "watermark"]:
        raise HTTPException(status_code=400, detail="Invalid overlay type")

    # Determine content
    if overlay_type == "text":
        if not content_text:
            raise HTTPException(status_code=400, detail="Text content required for text overlay")
        content = content_text
    else:  # image, video, watermark
        if not file:
            raise HTTPException(status_code=400, detail="File is required for image/video/watermark overlay")
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(UPLOAD_DIR, f"{int(datetime.utcnow().timestamp())}_{file.filename}")
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        content = file_path

    # Parse position JSON
    try:
        position_dict = json.loads(position) if position else None
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid position JSON")

    # Create overlay object
    overlay = models.Overlay(
        video_id=video_id,
        overlay_type=overlay_type,
        content=content,
        position=position_dict,
        start_time=start_time,
        end_time=end_time,
        font_size=font_size,
        font_color=font_color,
        created_at=datetime.utcnow()
    )

    # Save to DB
    db.add(overlay)
    db.commit()
    db.refresh(overlay)

    return {
        "overlay_id": overlay.id,
        "video_id": overlay.video_id,
        "overlay_type": overlay.overlay_type,
        "content": overlay.content,
        "position": overlay.position,
        "start_time": overlay.start_time,
        "end_time": overlay.end_time,
        "font_size": overlay.font_size,
        "font_color": overlay.font_color
    }
