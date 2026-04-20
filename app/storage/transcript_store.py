import json
import os
import threading

TRANSCRIPTS_DIR = os.path.join("data", "transcripts")

_lock = threading.Lock()


def _transcript_path(video_id: str) -> str:
    return os.path.join(TRANSCRIPTS_DIR, f"{video_id}.json")


def save_transcript(video_id: str, transcript: dict) -> None:
    os.makedirs(TRANSCRIPTS_DIR, exist_ok=True)
    with _lock:
        with open(_transcript_path(video_id), "w", encoding="utf-8") as f:
            json.dump(transcript, f, ensure_ascii=False)


def get_transcript(video_id: str) -> dict | None:
    path = _transcript_path(video_id)
    if not os.path.exists(path):
        return None
    with _lock:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
