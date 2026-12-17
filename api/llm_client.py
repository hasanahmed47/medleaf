import http.client
import json
import logging
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_FALLBACK_MODEL,
    LLM_MODEL,
    LLM_REASONING_EFFORT,
    LLM_TIMEOUT_SECONDS,
)

MAX_ATTEMPTS = 3
RETRYABLE_STATUS = {500, 502, 503, 504}

logger = logging.getLogger("medleaf")
MIN_INTERVAL_SECONDS = 0.0
_last_call_at = 0.0


def wait_for_slot():
    global _last_call_at
    wait = _last_call_at + MIN_INTERVAL_SECONDS - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_call_at = time.monotonic()

def build_request(model, system_prompt, user_message):
    body = {
        "model": model,
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }
    if LLM_REASONING_EFFORT:
        body["reasoning_effort"] = LLM_REASONING_EFFORT

    return Request(
        f"{LLM_BASE_URL}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {LLM_API_KEY}",
            "User-Agent": "medleaf/1.0",
        },
    )


def extract_text(payload):
    content = payload["choices"][0]["message"].get("content") or ""
    if not content.strip():
        raise RuntimeError("LLM returned an empty answer")
    return content.strip()


def call_model(model, system_prompt, user_message):
    request = build_request(model, system_prompt, user_message)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            wait_for_slot()
            with urlopen(request, timeout=LLM_TIMEOUT_SECONDS) as response:
                payload = json.load(response)
            return extract_text(payload)
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            if error.code not in RETRYABLE_STATUS or attempt == MAX_ATTEMPTS:
                raise RuntimeError(f"LLM request failed ({error.code}): {detail}") from error
        except (OSError, http.client.HTTPException) as error:
            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(f"LLM request failed: {error}") from error

        time.sleep(2**attempt)


def ask_llm(system_prompt, user_message):
    try:
        return call_model(LLM_MODEL, system_prompt, user_message)
    except RuntimeError as error:
        if not LLM_FALLBACK_MODEL:
            raise
        logger.warning("Primary model failed (%s). Trying %s", error, LLM_FALLBACK_MODEL)
        return call_model(LLM_FALLBACK_MODEL, system_prompt, user_message)
        