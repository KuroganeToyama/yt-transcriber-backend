import json


def build_translation_prompt(segments: list[dict]) -> str:
    payload = json.dumps(
        [{"index": i, "jp": seg["jp"]} for i, seg in enumerate(segments)],
        ensure_ascii=False,
        indent=None,
    )
    return f"""\
Translate the following Japanese subtitle segments into natural English.

Rules:
- Keep each translation concise to fit subtitle timing.
- Preserve speaker intent and nuance.
- Do NOT merge or split segments.
- Return ONLY valid JSON — no markdown fences.

Input:
{payload}

Output format:
{{"translations": [{{"index": 0, "en": "..."}}]}}
"""
