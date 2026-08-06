from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.job_runner import enqueue_job
from app.storage.cache_store import has_cache
from app.storage.jobs_store import create_job, get_job, update_job
from app.utils.hashing import generate_job_id
from app.utils.validation import validate_job_id, validate_video_id

router = APIRouter(prefix="/api/jobs")


class CreateJobRequest(BaseModel):
    videoId: str
    url: str
    title: str = ""


@router.post("/create", status_code=201)
def create_job_endpoint(body: CreateJobRequest):
    if not validate_video_id(body.videoId):
        raise HTTPException(status_code=400, detail="Invalid video ID")

    # Return immediately if we already have a transcript cached
    if has_cache(body.videoId):
        return {"jobId": None, "videoId": body.videoId, "status": "complete"}

    now = datetime.now(timezone.utc).isoformat()
    job_id = generate_job_id()
    job = create_job(
        {
            "jobId": job_id,
            "videoId": body.videoId,
            "url": body.url,
            "title": body.title,
            "status": "queued",
            "stage": None,
            "progress": 0.0,
            "error": None,
            "createdAt": now,
            "updatedAt": now,
        }
    )
    enqueue_job(job_id)
    return {"jobId": job["jobId"], "videoId": body.videoId, "status": "queued"}


@router.get("/{job_id}")
def get_job_endpoint(job_id: str):
    if not validate_job_id(job_id):
        raise HTTPException(status_code=400, detail="Invalid job ID")
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
            "jobId": job["jobId"],
            "videoId": job["videoId"],
            "state": {
                "status": job["status"],
                "stage": job["stage"],
                "progress": job["progress"],
                "error": job["error"],
            },
        }


@router.post("/{job_id}/cancel")
def cancel_job_endpoint(job_id: str):
    if not validate_job_id(job_id):
        raise HTTPException(status_code=400, detail="Invalid job ID")
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job["status"] in ("complete", "failed", "cancelled"):
        raise HTTPException(status_code=400, detail="Job already finished")
    updated = update_job(job_id, {"status": "cancelled"})
    return {"jobId": job_id, "status": updated["status"]}
