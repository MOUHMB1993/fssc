"""Claude API client, written with the standard library only.

The API key is read from the environment variable ANTHROPIC_API_KEY (set by the user).
It is never written to a file, a log or a report.
Nothing is sent unless the caller passes the spending check first (see budget.can_spend).
"""

import json
import os
import urllib.request
from typing import Optional

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"


class NoApiKey(RuntimeError):
    """Raised when no key is configured. The page shows a message instead of calling the API."""


def get_api_key() -> Optional[str]:
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    return key or None


def ask(model: str, system: str, user_text: str, max_tokens: int = 2000,
        timeout: int = 60, api_key: Optional[str] = None) -> dict:
    """Send one request. Returns {'text', 'input_tokens', 'output_tokens'}."""
    key = api_key or get_api_key()
    if not key:
        raise NoApiKey("Aucune clé API configurée (variable ANTHROPIC_API_KEY).")
    body = json.dumps({
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": user_text}],
    }).encode("utf-8")
    req = urllib.request.Request(API_URL, data=body, method="POST", headers={
        "x-api-key": key,
        "anthropic-version": API_VERSION,
        "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")
    usage = data.get("usage", {})
    return {
        "text": text,
        "input_tokens": int(usage.get("input_tokens", 0)),
        "output_tokens": int(usage.get("output_tokens", 0)),
    }
