def assemble_transcript(video_id: str, segments: list[dict]) -> dict:
    assembled: list[dict] = []
    for i, seg in enumerate(segments):
        assembled.append(
            {
                "id": f"seg_{i + 1:04d}",
                "start": round(seg["start"], 3),
                "end": round(seg["end"], 3),
                "jp": seg.get("jp", ""),
                "en": seg.get("en", ""),
            }
        )
    return {
        "videoId": video_id,
        "status": "complete",
        "segments": assembled,
    }
