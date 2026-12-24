"""Optional xAI API client. Standard library only.

Used only when XAI_API_KEY is present in the environment. The key is read
from the environment and never printed or written to disk.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

API_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = "grok-4"


def available() -> bool:
    return bool(os.environ.get("XAI_API_KEY"))


def ask_plan(mission: str, lane: str, seats: tuple[str, ...], model: str | None = None, timeout: float = 30.0) -> str:
    key = os.environ.get("XAI_API_KEY")
    if not key:
        raise RuntimeError("XAI_API_KEY is not set")
    body = {
        "model": model or os.environ.get("GROK_ZERO_MODEL", DEFAULT_MODEL),
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are LEAD of a small agent grid. Seats: " + ", ".join(seats) + ". Lane: " + lane + ". "
                    "Reply with one line per seat in the form SEAT: task. Verdict first, no filler."
                ),
            },
            {"role": "user", "content": mission},
        ],
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"xAI API returned HTTP {e.code}") from None
    return data["choices"][0]["message"]["content"].strip()
