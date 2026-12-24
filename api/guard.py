import hmac
import logging
import os
import threading
import time
from collections import deque

from fastapi import HTTPException, Request

logger = logging.getLogger("medleaf")

MAX_TRACKED_CLIENTS = 5000

LOCK = threading.Lock()
RECENT = {}
DAILY = {"day": None, "count": 0}


def setting(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def secret_matches(request):
    secret = os.environ.get("API_SHARED_SECRET", "")
    if not secret:
        return True
    given = request.headers.get("x-api-key", "")
    return hmac.compare_digest(given.encode(), secret.encode())


def client_id(request):
    if os.environ.get("API_SHARED_SECRET"):
        forwarded = request.headers.get("x-client-ip", "").strip()
        if forwarded:
            return forwarded[:64]
    return request.client.host if request.client else "unknown"


def too_many(message, wait):
    return HTTPException(
        status_code=429,
        detail=message,
        headers={"Retry-After": str(max(1, int(wait)))},
    )


def forget_idle_clients(now, window):
    if len(RECENT) < MAX_TRACKED_CLIENTS:
        return
    for key in [k for k, hits in RECENT.items() if not hits or now - hits[-1] > window]:
        del RECENT[key]


def check_limits(client, now, today):
    limit = setting("RATE_LIMIT_REQUESTS", 12)
    window = setting("RATE_LIMIT_WINDOW_SECONDS", 600)
    daily_limit = setting("DAILY_LIMIT", 400)

    with LOCK:
        if DAILY["day"] != today:
            DAILY["day"] = today
            DAILY["count"] = 0

        if DAILY["count"] >= daily_limit:
            raise too_many(
                "MedLeaf has reached its free daily limit. Please come back tomorrow.",
                3600,
            )

        forget_idle_clients(now, window)
        hits = RECENT.setdefault(client, deque())
        while hits and now - hits[0] > window:
            hits.popleft()

        if len(hits) >= limit:
            raise too_many(
                "You have asked a lot of questions in a short time. Please wait a few minutes and try again.",
                window - (now - hits[0]),
            )

        hits.append(now)
        DAILY["count"] += 1


def guard(request: Request):
    if not secret_matches(request):
        raise HTTPException(status_code=401, detail="Not allowed")
    check_limits(client_id(request), time.time(), time.strftime("%Y-%m-%d", time.gmtime()))