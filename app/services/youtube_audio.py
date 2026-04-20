import os

import yt_dlp


def download_audio(video_id: str, url: str, output_dir: str) -> str:
    output_template = os.path.join(output_dir, f"{video_id}.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        ext = info.get("ext", "webm")

    expected_path = os.path.join(output_dir, f"{video_id}.{ext}")
    if os.path.exists(expected_path):
        return expected_path

    # Fall back to scanning the directory if the extension differed
    for fname in sorted(os.listdir(output_dir)):
        if fname.startswith(video_id):
            return os.path.join(output_dir, fname)

    raise FileNotFoundError(f"Downloaded audio file not found for video {video_id}")
