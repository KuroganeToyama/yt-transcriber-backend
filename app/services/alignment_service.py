def align_segments(segments: list[dict]) -> list[dict]:
    result: list[dict] = []
    prev_end = 0

    for seg in segments:
        start = max(seg["start"], prev_end)
        end = max(seg["end"], start + 50)  # 50ms minimum segment duration
        result.append({**seg, "start": start, "end": end})
        prev_end = end

    return result
