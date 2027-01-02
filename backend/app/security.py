"""Small in-process request throttling. Use Redis/API gateway for multi-worker deployments."""
import time
from collections import defaultdict, deque
from threading import Lock
from fastapi import HTTPException

_BUCKETS = defaultdict(deque)
_LOCK = Lock()

def enforce_rate_limit(user_id: str, action: str, limit: int, window_seconds: int = 3600):
    now = time.monotonic()
    key = f"{user_id}:{action}"
    with _LOCK:
        bucket = _BUCKETS[key]
        while bucket and now - bucket[0] > window_seconds:
            bucket.popleft()
        if len(bucket) >= limit:
            raise HTTPException(status_code=429, detail="You've reached the short-term usage limit. Please wait a little and try again.")
        bucket.append(now)
        if len(_BUCKETS) > 5000:
            for old_key in list(_BUCKETS)[:1000]:
                if old_key != key:
                    _BUCKETS.pop(old_key, None)
