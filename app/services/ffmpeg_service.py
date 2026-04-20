import json
import os
import re
import subprocess

# Target chunk length — cuts will be made at the nearest silence to this boundary
DEFAULT_CHUNK_DURATION = 600

# How far either side of the target boundary to search for a silence point (seconds)
SILENCE_SEARCH_WINDOW = 30

# silencedetect thresholds
SILENCE_NOISE_THRESHOLD = "-40dB"
SILENCE_MIN_DURATION = 0.3   # seconds of continuous silence to qualify as a cut point


def _run(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, check=True, capture_output=True, text=True)


def get_duration(path: str) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            path,
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def convert_to_mp3(input_path: str, output_path: str) -> str:
    _run(
        [
            "ffmpeg",
            "-i", input_path,
            "-vn",
            "-ar", "16000",
            "-ac", "1",
            "-b:a", "64k",
            output_path,
            "-y",
        ]
    )
    return output_path


def _detect_silence_starts(path: str) -> list[float]:
    """Return a sorted list of silence-start timestamps (in seconds) for the audio file."""
    result = subprocess.run(
        [
            "ffmpeg",
            "-i", path,
            "-af", f"silencedetect=noise={SILENCE_NOISE_THRESHOLD}:d={SILENCE_MIN_DURATION}",
            "-f", "null",
            "-",
        ],
        capture_output=True,
        text=True,
    )
    # silencedetect writes to stderr
    output = result.stderr
    starts = [float(m) for m in re.findall(r"silence_start:\s*([\d.]+)", output)]
    return sorted(starts)


def _nearest_silence(silence_starts: list[float], target: float, window: float) -> float | None:
    """Return the silence-start timestamp closest to `target` within `window` seconds, or None."""
    candidates = [t for t in silence_starts if abs(t - target) <= window]
    if not candidates:
        return None
    return min(candidates, key=lambda t: abs(t - target))


def _extract_chunk(input_path: str, output_path: str, start: float, end: float | None) -> None:
    args = [
        "ffmpeg",
        "-i", input_path,
        "-ss", str(start),
    ]
    if end is not None:
        args += ["-t", str(end - start)]
    args += [
        "-vn",
        "-ar", "16000",
        "-ac", "1",
        "-b:a", "64k",
        output_path,
        "-y",
    ]
    _run(args)


def chunk_audio(
    input_path: str,
    output_dir: str,
    chunk_duration: int = DEFAULT_CHUNK_DURATION,
) -> list[tuple[str, float]]:
    duration = get_duration(input_path)

    # Single chunk — no splitting needed
    if duration <= chunk_duration:
        chunk_path = os.path.join(output_dir, "chunk_0000.mp3")
        _extract_chunk(input_path, chunk_path, 0.0, None)
        return [(chunk_path, 0.0)]

    silence_starts = _detect_silence_starts(input_path)

    # Build cut points: for each target boundary, use the nearest silence if
    # one exists within SILENCE_SEARCH_WINDOW seconds, otherwise hard-cut.
    cut_points: list[float] = [0.0]
    target = float(chunk_duration)
    while target < duration:
        nearest = _nearest_silence(silence_starts, target, SILENCE_SEARCH_WINDOW)
        cut_points.append(nearest if nearest is not None else target)
        target += chunk_duration
    cut_points.append(duration)

    # Deduplicate and sort (silence search windows can produce duplicates at
    # the start/end if the audio is very short relative to the chunk size)
    cut_points = sorted(set(cut_points))

    chunks: list[tuple[str, float]] = []
    for idx, (start, end) in enumerate(zip(cut_points, cut_points[1:])):
        chunk_path = os.path.join(output_dir, f"chunk_{idx:04d}.mp3")
        _extract_chunk(input_path, chunk_path, start, end)
        chunks.append((chunk_path, start))

    return chunks
