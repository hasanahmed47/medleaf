import http.client
import json
import logging
import re
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from .config import LLM_TIMEOUT_SECONDS, PROVIDERS

MAX_ATTEMPTS = 3
RETRYABLE_STATUS = {500, 502, 503, 504}
COOLDOWN_STATUS = {429}
DEFAULT_COOLDOWN_SECONDS = 60
MAX_COOLDOWN_SECONDS = 3600

QUOTA_ID = re.compile(r'"quotaId":\s*"([^"]+)"')
RETRY_DELAY = re.compile(r'"retryDelay":\s*"(\d+(?:\.\d+)?)s"')

MIN_INTERVAL_SECONDS = 0.0
_last_call_at = 0.0
_cooldown_until = {}

logger = logging.getLogger("medleaf")


def wait_for_slot():
    global _last_call_at
    wait = _last_call_at + MIN_INTERVAL_SECONDS - time.monotonic()
    if wait > 0:
        time.sleep(wait)
    _last_call_at = time.monotonic()


def build_request(provider, system_prompt, user_message):
    body = {
        "model": provider["model"],
        "temperature": 0,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
    }
    if provider["reasoning_effort"]:
        body["reasoning_effort"] = provider["reasoning_effort"]

    return Request(
        f"{provider['base_url']}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {provider['api_key']}",
            "User-Agent": "medleaf/1.0",
        },
    )


def extract_text(payload):
    content = payload["choices"][0]["message"].get("content") or ""
    if not content.strip():
        raise RuntimeError("LLM returned an empty answer")
    return content.strip()


def describe_rate_limit(detail):
    quotas = sorted(set(QUOTA_ID.findall(detail)))
    quota_name = ", ".join(quotas) if quotas else "unknown quota"
    delay = RETRY_DELAY.search(detail)
    if delay:
        wait = min(float(delay.group(1)) + 1, MAX_COOLDOWN_SECONDS)
    else:
        wait = DEFAULT_COOLDOWN_SECONDS
    return quota_name, wait


def call_provider(provider, system_prompt, user_message):
    request = build_request(provider, system_prompt, user_message)

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            wait_for_slot()
            with urlopen(request, timeout=LLM_TIMEOUT_SECONDS) as response:
                payload = json.load(response)
            return extract_text(payload)
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")
            if error.code in COOLDOWN_STATUS:
                quota_name, wait = describe_rate_limit(detail)
                _cooldown_until[provider["name"]] = time.monotonic() + wait
                raise RuntimeError(
                    f"rate limited (429) on {quota_name}, retry in {wait:.0f}s"
                ) from error
            if error.code not in RETRYABLE_STATUS or attempt == MAX_ATTEMPTS:
                raise RuntimeError(
                    f"LLM request failed ({error.code}): {detail[:300]}"
                ) from error
        except (OSError, http.client.HTTPException) as error:
            if attempt == MAX_ATTEMPTS:
                raise RuntimeError(f"LLM request failed: {error}") from error

        time.sleep(2**attempt)


def cooldown_left(provider):
    return _cooldown_until.get(provider["name"], 0) - time.monotonic()


def ask_llm(system_prompt, user_message):
    errors = []
    for provider in PROVIDERS:
        left = cooldown_left(provider)
        if left > 0:
            errors.append(f"{provider['name']}: cooling down for {left:.0f}s")
            continue
        try:
            return call_provider(provider, system_prompt, user_message)
        except RuntimeError as error:
            logger.warning("Provider %s failed: %s", provider["name"], error)
            errors.append(f"{provider['name']}: {error}")

    raise RuntimeError("All LLM providers failed. " + " | ".join(errors))