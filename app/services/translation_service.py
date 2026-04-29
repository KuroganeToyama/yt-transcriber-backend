import json

import openai

from app.prompts.translate_segments import build_translation_prompt
from app.prompts.smooth_segments import build_smoothing_prompt

TRANSLATION_BATCH_SIZE = 50
SMOOTHING_BATCH_SIZE = 100


def _get_client() -> openai.OpenAI:
    return openai.OpenAI()


def _translate_batch(batch: list[dict], client: openai.OpenAI) -> list[dict]:
    prompt = build_translation_prompt(batch)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional Japanese-to-English subtitle translator. "
                    "Output only valid JSON."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    content = json.loads(response.choices[0].message.content)
    translations = {t["index"]: t["en"] for t in content.get("translations", [])}
    return [{**seg, "en": translations.get(i, "")} for i, seg in enumerate(batch)]


def _smooth_batch(batch: list[dict], client: openai.OpenAI) -> list[dict]:
    prompt = build_smoothing_prompt(batch)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an English subtitle editor. "
                    "Output only valid JSON."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.3,
    )
    content = json.loads(response.choices[0].message.content)
    improvements = {s["index"]: s["en"] for s in content.get("segments", [])}
    return [{**seg, "en": improvements.get(i, seg["en"])} for i, seg in enumerate(batch)]


def translate_title(title: str) -> str:
    """Translate a Japanese video title to English. Returns empty string if title is empty."""
    if not title:
        return ""
    client = _get_client()
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": (
                    "Translate the following Japanese YouTube video title into natural English. "
                    "Return only the translated title, nothing else."
                ),
            },
            {"role": "user", "content": title},
        ],
        temperature=0.3,
        max_tokens=200,
    )
    return response.choices[0].message.content.strip()


def translate_segments(segments: list[dict], smooth: bool = True) -> list[dict]:
    client = _get_client()
    translated: list[dict] = []

    for i in range(0, len(segments), TRANSLATION_BATCH_SIZE):
        batch = segments[i : i + TRANSLATION_BATCH_SIZE]
        translated.extend(_translate_batch(batch, client))

    if not smooth:
        return translated

    smoothed: list[dict] = []
    for i in range(0, len(translated), SMOOTHING_BATCH_SIZE):
        batch = translated[i : i + SMOOTHING_BATCH_SIZE]
        smoothed.extend(_smooth_batch(batch, client))

    return smoothed
