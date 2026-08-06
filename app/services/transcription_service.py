import openai


def _get_client() -> openai.OpenAI:
    return openai.OpenAI()


def transcribe_chunk(audio_path: str, offset: float) -> list[dict]:
    client = _get_client()
    with open(audio_path, "rb") as f:
        response = client.audio.transcriptions.create(
            model="whisper-1",
            file=f,
            response_format="verbose_json",
            language="ja",
        )

    segments: list[dict] = []
    for seg in response.segments:
        segments.append(
            {
                # store as integer milliseconds — avoids float drift when
                # offsets accumulate across many chunks in long videos
                "start": round((seg.start + offset) * 1000),
                "end": round((seg.end + offset) * 1000),
                "jp": seg.text.strip(),
            }
        )
    return segments


def transcribe_audio(chunks: list[tuple[str, float]]) -> list[dict]:
    all_segments: list[dict] = []
    for chunk_path, offset in chunks:
        segments = transcribe_chunk(chunk_path, offset)
        all_segments.extend(segments)
    return all_segments
