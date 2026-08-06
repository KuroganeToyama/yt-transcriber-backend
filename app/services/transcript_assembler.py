def assemble_transcript(video_id: str, segments: list[dict], title_en: str = "") -> dict:
    assembled: list[dict] = []
    for i, seg in enumerate(segments):
        assembled.append(
            {
                "id": f"seg_{i + 1:04d}",
                "start": round(seg["start"]),
                "end": round(seg["end"]),
                "jp": seg.get("jp", ""),
                "en": seg.get("en", ""),
            }
        )
    return {
        "videoId": video_id,
        "titleEn": title_en,
        "status": "complete",
        "segments": assembled,
    }
