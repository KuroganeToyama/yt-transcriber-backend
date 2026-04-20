import re

_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")
_JOB_ID_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)


def validate_video_id(video_id: str) -> bool:
    return bool(_VIDEO_ID_RE.match(video_id))


def validate_job_id(job_id: str) -> bool:
    return bool(_JOB_ID_RE.match(job_id))


def validate_youtube_url(url: str) -> bool:
    return "youtube.com/watch" in url or "youtu.be/" in url
