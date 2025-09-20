-- migrations.sql

-- Table: videos
CREATE TABLE videos (
    id SERIAL PRIMARY KEY,
    filename VARCHAR NOT NULL,
    duration FLOAT,
    size FLOAT,
    filepath VARCHAR NOT NULL,
    upload_time TIMESTAMPTZ DEFAULT now()
);

-- Table: trimmed_videos
CREATE TABLE trimmed_videos (
    id SERIAL PRIMARY KEY,
    original_video_id INT REFERENCES videos(id) ON DELETE CASCADE,
    filename VARCHAR NOT NULL,
    duration FLOAT NOT NULL,
    size INT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Table: overlays
CREATE TABLE overlays (
    id SERIAL PRIMARY KEY,
    video_id INT REFERENCES videos(id) ON DELETE CASCADE,
    overlay_type VARCHAR NOT NULL,      -- 'text', 'image', 'video', 'watermark'
    content VARCHAR NOT NULL,           -- text content or file path
    position JSON,
    start_time FLOAT NOT NULL,
    end_time FLOAT NOT NULL,
    font_size INT,
    font_color VARCHAR,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Table: jobs
CREATE TABLE jobs (
    id SERIAL PRIMARY KEY,
    video_id INT REFERENCES videos(id) ON DELETE CASCADE,
    job_type VARCHAR,                   -- 'upload', 'trim', 'overlay'
    status VARCHAR DEFAULT 'pending',   -- pending, processing, done, failed
    result_path VARCHAR,
    created_at TIMESTAMPTZ DEFAULT now(),
    meta JSONB
);

-- Table: video_qualities
CREATE TABLE video_qualities (
    id SERIAL PRIMARY KEY,
    video_id INT REFERENCES videos(id) ON DELETE CASCADE,
    quality VARCHAR NOT NULL,           -- e.g., '1080p', '720p', '480p'
    filepath VARCHAR NOT NULL,
    size FLOAT,
    duration FLOAT,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Indexes for faster lookup (optional)
CREATE INDEX idx_videos_filename ON videos(filename);
CREATE INDEX idx_trimmed_videos_original ON trimmed_videos(original_video_id);
CREATE INDEX idx_overlays_video ON overlays(video_id);
CREATE INDEX idx_jobs_video ON jobs(video_id);
CREATE INDEX idx_video_qualities_video ON video_qualities(video_id);
