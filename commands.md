# FFmpeg Commands for Video Service

This document contains commonly used FFmpeg commands integrated into the video processing services for overlay, trimming, and multi-quality generation.

---

## 1. Overlay Video with Text

```bash
ffmpeg -i input.mp4 -vf "drawtext=text='Your Text':fontfile=fonts/hindi.ttf:x=100:y=50:fontsize=24:fontcolor=white:enable='between(t,0,5)'" -c:a copy output.mp4
```

## 2. Overlay Video with Image/Watermark

```bash
ffmpeg -i input.mp4 -i watermark.png -filter_complex "overlay=x=100:y=50:enable='between(t,0,5)'" -c:a copy output.mp4
```

## 3. Overlay Video with Another Video

```bash
ffmpeg -i input.mp4 -i overlay_video.mp4 -filter_complex "overlay=x=100:y=50:enable='between(t,0,5)'" -c:a copy output.mp4
```

## 4. Trim Video

```bash
ffmpeg -i input.mp4 -ss 00:00:05 -to 00:00:10 -c copy trimmed_output.mp4
```

## 5. Generate Multiple Quality Versions

### 1080p

```bash
ffmpeg -i input.mp4 -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -c:a aac -preset ultrafast -crf 23 output_1080p.mp4
```

### 720p

```bash
ffmpeg -i input.mp4 -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -c:a aac -preset ultrafast -crf 23 output_720p.mp4
```

### 480p

```bash
ffmpeg -i input.mp4 -vf "scale=854:480:force_original_aspect_ratio=decrease,pad=854:480:(ow-iw)/2:(oh-ih)/2" -c:v libx264 -c:a aac -preset ultrafast -crf 23 output_480p.mp4
```
