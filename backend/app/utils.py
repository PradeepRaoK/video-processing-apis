from sqlalchemy.orm import Session
from . import models, database
from .constant import UPLOAD_DIR
import os
import ffmpeg
from langdetect import detect
import json

# Method to get db instance
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Method to process uploaded video 
def process_uploaded_video(video_id: int, job_id: int):
    db = database.SessionLocal()
    try:
        job = db.query(models.Job).filter(models.Job.id == job_id).first()
        if not job:
            return

        job.status = "processing"
        db.commit()

        video = db.query(models.Video).filter(models.Video.id == video_id).first()
        filepath = os.path.join(UPLOAD_DIR, video.filename)

        # 🔹 Extract metadata
        probe = ffmpeg.probe(filepath)
        video.duration = float(probe['format']['duration'])
        video.size = os.path.getsize(filepath) / (1024 * 1024)
        db.commit()

        # 🔹 Define qualities and resolutions
        qualities = {
            "1080p": "1920:1080",
            "720p": "1280:720",
            "480p": "854:480",
        }

        output_paths = {}

        for quality, resolution in qualities.items():
            # Example: uploads/1_1080p.mp4
            output_file = os.path.join(UPLOAD_DIR, f"{video.id}_{quality}.mp4")

            (
                ffmpeg
                .input(filepath)
                .output(
                    output_file,
                    vf=f"scale={resolution}:force_original_aspect_ratio=decrease,"
                       f"pad={resolution}:(ow-iw)/2:(oh-ih)/2",
                    vcodec="libx264",
                    acodec="aac",
                    preset="ultrafast",
                    crf=23
                )
                .overwrite_output()
                .run(quiet=True)
            )

            # Save each quality in DB
            vq = models.VideoQuality(
                video_id=video.id,
                quality=quality,
                filepath=output_file,
                duration=video.duration,
                size=os.path.getsize(output_file) / (1024 * 1024),
            )
            db.add(vq)

            output_paths[quality] = output_file

        # 🔹 Commit all VideoQuality records
        db.commit()

        # 🔹 Update video record with generated quality file paths (JSON)
        video.resolution_files = output_paths
        db.commit()

        # 🔹 Update job
        job.status = "done"
        job.result_path = json.dumps(output_paths)  # Save all paths
        db.commit()

    except Exception as e:
        db.rollback()
        if job:
            job.status = "failed"
            job.result_path = str(e)
            db.commit()
        raise
    finally:
        db.close()

# Method to process trimming of video
def process_trim_video(video_id, start_time, end_time, trimmed_path, job_id, db: Session):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    try:
        job.status = "processing"
        db.commit()

        video = db.query(models.Video).filter(models.Video.id == video_id).first()
        original_path = os.path.join(UPLOAD_DIR, video.filename)

        ffmpeg.input(original_path, ss=start_time, to=end_time).output(trimmed_path, c="copy").run(overwrite_output=True)

        # Save trimmed video info
        probe = ffmpeg.probe(trimmed_path)
        duration = float(probe['format']['duration'])
        size = os.path.getsize(trimmed_path)

        trimmed_video = models.TrimmedVideo(
            original_video_id=video.id,
            filename=os.path.basename(trimmed_path),
            duration=duration,
            size=size
        )
        db.add(trimmed_video)
        db.commit()

        job.status = "done"
        job.result_path = trimmed_path
        db.commit()
    except Exception as e:
        job.status = "failed"
        db.commit()

# Language map to overlay indian language texts
LANGUAGE_FONT_MAP = {
    "hi": "fonts/hindi.ttf",
    "kn": "fonts/kannada.ttf"
}

# Method to get fonts for language texts
def get_font_for_text(text: str) -> str:
    try:
        lang_code = detect(text)
        return LANGUAGE_FONT_MAP.get(lang_code)
    except:
        return None
    

# Method to process overlay handling text, image, video overlays
def process_overlay_with_job(video_id: int, job_id: int, db: Session):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job:
        return
    try:
        job.status = "processing"
        db.commit()

        video = db.query(models.Video).filter(models.Video.id == video_id).first()
        input_path = os.path.join(UPLOAD_DIR, video.filename)
        output_path = os.path.join(UPLOAD_DIR, f"overlay_{video.filename}")

        overlays = db.query(models.Overlay).filter(models.Overlay.video_id == video_id).all()
        stream = ffmpeg.input(input_path)

        for ov in overlays:
            if ov.overlay_type == "text":
                font_path = get_font_for_text(ov.content)
                stream = ffmpeg.drawtext(
                    stream,
                    text=ov.content,
                    x=ov.position.get("x",0),
                    y=ov.position.get("y",0),
                    fontsize=ov.font_size or 24,
                    fontcolor=ov.font_color or "white",
                    fontfile=font_path,
                    enable=f'between(t,{ov.start_time},{ov.end_time})'
                )
            elif ov.overlay_type in ["image", "watermark"]:
                # Image overlay
                overlay_input = ffmpeg.input(ov.content, loop=1, t=ov.end_time - ov.start_time)
                stream = ffmpeg.overlay(
                    stream,
                    overlay_input,
                    x=ov.position.get("x", 0),
                    y=ov.position.get("y", 0),
                    enable=f'between(t,{ov.start_time},{ov.end_time})'
                )
            elif ov.overlay_type == "video":
                # Video overlay
                overlay_input = ffmpeg.input(ov.content)
                stream = ffmpeg.overlay(
                    stream,
                    overlay_input,
                    x=ov.position.get("x", 0),
                    y=ov.position.get("y", 0),
                    enable=f'between(t,{ov.start_time},{ov.end_time})'
                )

        ffmpeg.output(stream, output_path, vcodec='libx264', preset='veryfast').run(overwrite_output=True)

        job.status = "done"
        job.result_path = output_path
        db.commit()
    except Exception as e:
        job.status = "failed"
        db.commit()