import json


def build_smoothing_prompt(segments: list[dict]) -> str:
    payload = json.dumps(
        [{"index": i, "en": seg["en"]} for i, seg in enumerate(segments)],
        ensure_ascii=False,
        indent=None,
    )
    return f"""\
Review and improve the following English subtitle translations for naturalness and fluency.

Rules:
- Keep the meaning faithful to the original.
- Fix awkward phrasing, grammar, and unnatural word choices.
- Keep translations concise for subtitle timing — do not expand them significantly.
- Do NOT merge or split segments.
- Return ONLY valid JSON — no markdown fences.

Input:
{payload}

Output format:
{{"segments": [{{"index": 0, "en": "..."}}]}}
"""
