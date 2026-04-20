import json
import os
import threading
from datetime import datetime, timezone

JOBS_DIR = os.path.join("data", "jobs")

_lock = threading.Lock()


def _job_path(job_id: str) -> str:
    return os.path.join(JOBS_DIR, f"{job_id}.json")


def create_job(job: dict) -> dict:
    os.makedirs(JOBS_DIR, exist_ok=True)
    with _lock:
        with open(_job_path(job["jobId"]), "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False)
    return job


def get_job(job_id: str) -> dict | None:
    path = _job_path(job_id)
    if not os.path.exists(path):
        return None
    with _lock:
        with open(path, encoding="utf-8") as f:
            return json.load(f)


def update_job(job_id: str, updates: dict) -> dict | None:
    with _lock:
        path = _job_path(job_id)
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as f:
            job = json.load(f)
        job.update(updates)
        job["updatedAt"] = datetime.now(timezone.utc).isoformat()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(job, f, ensure_ascii=False)
    return job
