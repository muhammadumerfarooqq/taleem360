"""At most N photos per minute per person. In memory only, so a restart clears it."""
import math
import time
from collections import deque

from ..errors import ApiError


class RateLimit:
    def __init__(self, limit: int, window: float = 60.0, clock=time.monotonic):
        self._limit, self._window, self._clock = limit, window, clock
        self._times: dict[str, deque[float]] = {}
        self._cleaned = clock()

    def check(self, user_id: str) -> None:
        """Counts one photo, or raises 429. A refused photo is not counted."""
        now = self._clock()
        old = now - self._window
        if self._cleaned <= old:  # forget people who stopped scanning
            self._times = {u: t for u, t in self._times.items() if t[-1] > old}
            self._cleaned = now
        times = self._times.setdefault(user_id, deque())
        while times and times[0] <= old:
            times.popleft()
        if len(times) >= self._limit:
            wait = max(1, math.ceil(times[0] + self._window - now))
            raise ApiError(429, "rate_limited", "Too many photos. Wait a moment and try again.", {"Retry-After": str(wait)})
        times.append(now)
