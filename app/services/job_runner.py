import logging
import os
import queue
import shutil
import threading

from app.services.alignment_service import align_segments
from app.services.ffmpeg_service import chunk_audio, convert_to_mp3
from app.services.transcript_assembler import assemble_transcript
from app.services.transcription_service import transcribe_chunk
from app.services.translation_service import translate_segments, translate_title
from app.services.youtube_audio import download_audio
from app.storage.cache_store import has_cache
from app.storage.jobs_store import get_job, update_job
from app.storage.transcript_store import get_transcript, save_transcript

logger = logging.getLogger(__name__)

_job_queue: queue.Queue[str] = queue.Queue()
_worker_thread: threading.Thread | None = None


def start_worker() -> None:
    global _worker_thread
    _worker_thread = threading.Thread(target=_worker_loop, daemon=True, name="job-worker")
    _worker_thread.start()
    logger.info("Job worker started")


def enqueue_job(job_id: str) -> None:
    _job_queue.put(job_id)


def _worker_loop() -> None:
    while True:
        job_id = _job_queue.get()
        try:
            _process_job(job_id)
        except Exception as exc:
            logger.exception("Job %s failed: %s", job_id, exc)
            update_job(job_id, {"status": "failed", "error": str(exc)})
        finally:
            _job_queue.task_done()


def _is_cancelled(job_id: str) -> bool:
    job = get_job(job_id)
    return job is None or job["status"] == "cancelled"


def _process_job(job_id: str) -> None:
    job = get_job(job_id)
    if job is None or job["status"] == "cancelled":
        return

    video_id = job["videoId"]
    url = job["url"]

    # Return immediately if we already have a transcript for this video
    if has_cache(video_id):
        update_job(job_id, {"status": "complete", "progress": 1.0})
        return

    temp_dir = os.path.join("data", "temp", job_id)
    os.makedirs(temp_dir, exist_ok=True)

    try:
        # 1 — Download audio
        update_job(job_id, {"status": "processing", "stage": "downloading", "progress": 0.05})
        raw_path = download_audio(video_id, url, temp_dir)

        if _is_cancelled(job_id):
            return

        # 2 — Convert to 16 kHz mono MP3
        update_job(job_id, {"stage": "preprocessing", "progress": 0.15})
        mp3_path = os.path.join(temp_dir, f"{video_id}.mp3")
        convert_to_mp3(raw_path, mp3_path)

        if _is_cancelled(job_id):
            return

        # 3 — Split into chunks
        update_job(job_id, {"stage": "transcribing", "progress": 0.20})
        chunks = chunk_audio(mp3_path, temp_dir)

        # 4 — Transcribe each chunk with Whisper
        all_segments: list[dict] = []
        for i, (chunk_path, offset) in enumerate(chunks):
            if _is_cancelled(job_id):
                return
            progress = 0.20 + 0.40 * ((i + 1) / len(chunks))
            update_job(job_id, {"stage": "transcribing", "progress": round(progress, 2)})
            segments = transcribe_chunk(chunk_path, offset)
            all_segments.extend(segments)

        if _is_cancelled(job_id):
            return

        # 5 — Translate (with smoothing pass)
        update_job(job_id, {"stage": "translating", "progress": 0.65})
        all_segments = translate_segments(all_segments)

        if _is_cancelled(job_id):
            return

        # 6 — Translate title
        title_en = translate_title(job.get("title", ""))

        # 7 — Align timestamps
        update_job(job_id, {"stage": "assembling", "progress": 0.90})
        all_segments = align_segments(all_segments)

        # 8 — Assemble and persist
        transcript = assemble_transcript(video_id, all_segments, title_en=title_en)
        save_transcript(video_id, transcript)
        update_job(job_id, {"status": "complete", "stage": None, "progress": 1.0})

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
