from app.storage.transcript_store import get_transcript, save_transcript


def has_cache(video_id: str) -> bool:
    return get_transcript(video_id) is not None


def get_cached_transcript(video_id: str) -> dict | None:
    return get_transcript(video_id)


def set_cache(video_id: str, transcript: dict) -> None:
    save_transcript(video_id, transcript)
