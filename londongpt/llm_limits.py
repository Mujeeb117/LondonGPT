
import os
import time
from collections import deque
from threading import Lock

_calls = deque()
_lock = Lock()


def check_llm_limit():
    minute_limit = int(os.getenv("LLM_REQUESTS_PER_MINUTE", "6"))
    daily_limit = int(os.getenv("LLM_REQUESTS_PER_DAY", "100"))

    now = time.monotonic()

    with _lock:
        while _calls and now - _calls[0] >= 86400:
            _calls.popleft()

        recent = sum(
            1 for timestamp in _calls
            if now - timestamp < 60
        )

        if recent >= minute_limit:
            raise ValueError(
                "AI minute limit reached. Please try again later."
            )

        if len(_calls) >= daily_limit:
            raise ValueError(
                "AI daily usage limit reached."
            )

        _calls.append(now)
