"""
LLM service — Groq (free tier) via the groq SDK.

Only this file needs to change to swap AI providers.
The routers call complete() and complete_json() and know nothing about Groq.
"""

import json
import os

from groq import Groq
from fastapi import HTTPException

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise HTTPException(500, "GROQ_API_KEY not set. Add it to your .env file.")
        _client = Groq(api_key=api_key)
    return _client


def complete(prompt, max_tokens=2048):
    """Send a prompt to Groq and return the raw text response."""
    client = _get_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def complete_json(prompt, max_tokens=2048, label="response"):
    """
    Send a prompt expecting a JSON response.
    Strips markdown fences if the model wraps the output, then parses.
    """
    raw = complete(prompt, max_tokens)

    text = raw
    if text.startswith("```"):
        lines = text.splitlines()
        end = -1 if lines[-1].strip() == "```" else len(lines)
        text = "\n".join(lines[1:end])

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            500,
            f"Failed to parse {label} from Groq. "
            f"JSONDecodeError: {exc}. Preview: {raw[:300]}",
        )
