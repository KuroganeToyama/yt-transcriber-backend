from contextlib import asynccontextmanager
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from app.routes import jobs, transcripts
from app.services.job_runner import start_worker


@asynccontextmanager
async def lifespan(app: FastAPI):
    for directory in [
        "data/jobs",
        "data/transcripts",
        "data/cache",
        "data/temp",
    ]:
        os.makedirs(directory, exist_ok=True)
    start_worker()
    yield


app = FastAPI(title="YouTube Transcript Backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(transcripts.router)


@app.get("/health")
def health():
    return {"status": "ok"}
