"""Request limits for the public demo.

The live backend runs as one Render instance, so a counter kept in
memory is enough to stop one visitor, or one script, from using up the
free Gemini quota. Every caller keeps a list of the times it made a
call; once it has `limit` calls inside `window_seconds` it is refused
until the oldest one ages out.

Nothing here touches the network or the disk, so it is cheap to test.
"""
import time
from collections import deque


class SlidingWindow:
    """Allow `limit` calls per key in any `window_seconds` stretch."""

    def __init__(self, limit, window_seconds, clock=time.monotonic, max_keys=2000):
        self.limit = int(limit)
        self.window = float(window_seconds)
        self._clock = clock
        self._max_keys = int(max_keys)
        self._hits = {}

    def _recent(self, key):
        """Drop the calls that fell out of the window and return the rest."""
        now = self._clock()
        hits = self._hits.get(key)
        if hits is None:
            return deque(), now
        while hits and now - hits[0] >= self.window:
            hits.popleft()
        return hits, now

    def allow(self, key):
        """Count one call. False means the caller is over the limit."""
        hits, now = self._recent(key)
        if len(hits) >= self.limit:
            self._hits[key] = hits
            return False
        hits.append(now)
        self._hits[key] = hits
        if len(self._hits) > self._max_keys:
            self._forget_oldest()
        return True

    def retry_after(self, key):
        """Seconds until this key may call again; 0 when it may call now."""
        hits, now = self._recent(key)
        if len(hits) < self.limit:
            return 0
        return max(1, int(round(self.window - (now - hits[0]))))

    def forget(self, key):
        self._hits.pop(key, None)

    def _forget_oldest(self):
        excess = len(self._hits) - self._max_keys
        for key in list(self._hits)[:excess]:
            self._hits.pop(key, None)
