# YouTube Transcript Backend

Local Python backend that extracts Japanese audio from YouTube videos, transcribes with OpenAI Whisper, translates to English with GPT-4o, and serves time-aligned transcript JSON to the Firefox extension.

## Requirements

- Python 3.11+
- [ffmpeg](https://ffmpeg.org/download.html) installed and on `PATH`
- OpenAI API key

## Setup

```bash
# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure API key
copy .env.example .env
# Edit .env and set OPENAI_API_KEY
```

## Running

```bash
python run.py
```

The server starts on `http://127.0.0.1:8000`.

## API

### POST /api/jobs/create
Submit a video for processing.

**Request body**
```json
{ "videoId": "abc123", "url": "https://www.youtube.com/watch?v=abc123", "title": "Video title" }
```

**Response**
```json
{ "jobId": "uuid", "status": "queued" }
```

### GET /api/jobs/{job_id}
Poll job status.

**Response fields**
| Field | Values |
|-------|--------|
| `status` | `queued` \| `processing` \| `complete` \| `failed` \| `cancelled` |
| `stage` | `downloading` \| `preprocessing` \| `transcribing` \| `translating` \| `assembling` \| `null` |
| `progress` | `0.0` – `1.0` |
| `error` | error message string or `null` |

### POST /api/jobs/{job_id}/cancel
Cancel a queued or in-progress job.

### GET /api/transcripts/{video_id}
Fetch the completed transcript. Returns 404 until the job is complete.

**Response**
```json
{
  "videoId": "abc123",
  "status": "complete",
  "segments": [
    { "id": "seg_0001", "start": 0.0, "end": 2.4, "jp": "こんにちは", "en": "Hello" }
  ]
}
```

## Project structure

```
app/
├── main.py                    FastAPI app + lifespan
├── routes/
│   ├── jobs.py                create / status / cancel
│   └── transcripts.py         fetch transcript
├── services/
│   ├── youtube_audio.py       yt-dlp download
│   ├── ffmpeg_service.py      convert + silence-based chunk audio
│   ├── transcription_service.py  Whisper API
│   ├── translation_service.py    GPT-4o translation + smoothing
│   ├── alignment_service.py   monotonic timestamp fix
│   ├── transcript_assembler.py   final JSON assembly
│   └── job_runner.py          background worker thread
├── storage/
│   ├── jobs_store.py          job JSON files
│   ├── transcript_store.py    transcript JSON files
│   └── cache_store.py         cache facade
├── prompts/
│   ├── translate_segments.py  translation prompt builder
│   └── smooth_segments.py     smoothing prompt builder
└── utils/
    ├── time_utils.py
    ├── hashing.py
    └── validation.py
data/
├── jobs/           runtime job state (gitignored)
├── transcripts/    completed transcripts (gitignored)
├── cache/          (gitignored)
└── temp/           intermediate audio files (gitignored)
```
