def align_segments(segments: list[dict]) -> list[dict]:
    result: list[dict] = []
    prev_end = 0.0

    for seg in segments:
        start = max(seg["start"], prev_end)
        end = max(seg["end"], start + 0.05)
        result.append({**seg, "start": start, "end": end})
        prev_end = end

    return result
