import json
import time
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from config import API_URL

MAX_ATTEMPTS = 4
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def fetch_labels(medicine, limit=10):
    query = {
        "search": f'openfda.generic_name.exact:"{medicine.upper()}"',
        "sort": "effective_time:desc",
        "limit": limit,
    }
    url = f"{API_URL}?{urlencode(query)}"

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            with urlopen(url, timeout=30) as response:
                payload = json.load(response)
            return payload.get("results", [])
        except HTTPError as error:
            if error.code == 404:
                return []
            if error.code not in RETRYABLE_STATUS:
                raise
        except (URLError, HTTPException, ConnectionError, TimeoutError):
            pass

        if attempt == MAX_ATTEMPTS:
            raise RuntimeError(f"Could not fetch {medicine} after {MAX_ATTEMPTS} attempts")

        wait = 2 ** attempt
        print(f"  retry {attempt} for {medicine} in {wait}s")
        time.sleep(wait)