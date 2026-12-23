"""Sequential OpenRouter client. Only transport failures get retried."""

import email.utils
import http.client
import json
import os
import random
import time
import urllib.error
import urllib.request as u

model = "nvidia/nemotron-3.5-lightning:free"
_last = None


def retry_after(headers):
    value = (headers or {}).get("Retry-After")
    if not value:
        return 0
    try:
        return max(0, float(value))
    except ValueError:
        try:
            return max(
                0, email.utils.parsedate_to_datetime(value).timestamp() - time.time()
            )
        except (ValueError, TypeError, OverflowError):
            return 0


def call(payload, before_send):
    global _last
    key = os.environ["OPENROUTER_API_KEY"]
    req = u.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        json.dumps(
            dict(model=model, temperature=0, max_tokens=2048, **payload)
        ).encode(),
        {"Authorization": "Bearer " + key, "Content-Type": "application/json"},
    )
    attempts = []
    for i in range(4):
        if _last is not None:
            time.sleep(max(0, _last + 3.2 - time.monotonic()))
        before_send()
        _last = time.monotonic()
        delay = 0
        try:
            with u.urlopen(req, timeout=70) as r:
                result = json.load(r)
            if not isinstance(result, dict):
                raise ValueError("Invalid API response")
            status = 200
            if not result.get("choices") and isinstance(result.get("error"), dict):
                status = result["error"].get("code", 200)
        except urllib.error.HTTPError as e:
            status = e.code
            delay = retry_after(e.headers)
            try:
                detail = e.read().decode(errors="replace")
            except (OSError, http.client.HTTPException):
                detail = str(e.reason)
            result = dict(error=detail.replace(key, "***")[:400], status=status)
        except (OSError, http.client.HTTPException, ValueError) as e:
            status = "transport"
            result = dict(error=str(e).replace(key, "***")[:400])
        attempts.append(dict(status=status))
        error = str(result.get("error", "")).lower()
        if (
            i == 3
            or status not in (408, 429, 500, 502, 503, 504, "transport")
            or delay > 90
            or (
                status == 429
                and any(
                    word in error
                    for word in ("per day", "per-day", "daily", "free-models-per-day")
                )
            )
        ):
            result["attempts"] = attempts
            return result
        wait = max(delay, (10 if status == 429 else 3) * 2**i) + random.random()
        attempts[-1]["backoff_seconds"] = round(wait, 2)
        time.sleep(wait)
