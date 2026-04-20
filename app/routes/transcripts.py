from fastapi import APIRouter, HTTPException

from app.storage.transcript_store import get_transcript
from app.utils.validation import validate_video_id

router = APIRouter(prefix="/api/transcripts")


@router.get("/{video_id}")
def get_transcript_endpoint(video_id: str):
    if not validate_video_id(video_id):
        raise HTTPException(status_code=400, detail="Invalid video ID")
    transcript = get_transcript(video_id)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return transcript
