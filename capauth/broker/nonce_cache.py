"""Replay state: rid -> expiry, bounded by request rate times window (SPEC §7)."""
import threading


class NonceCache:
    def __init__(self, window_ms: int):
        self.window_ms = window_ms
        self._expiry: dict[bytes, int] = {}
        self._lock = threading.Lock()

    def seen(self, rid: bytes, t: int) -> bool:
        return self._expiry.get(rid, t - 1) >= t  # inclusive, like the timestamp checks it has to outlive

    def check_and_insert(self, rid: bytes, t: int) -> bool:
        """True exactly once per rid and window, also under concurrent callers."""
        with self._lock:
            while self._expiry and (oldest := next(iter(self._expiry.items())))[1] < t:
                del self._expiry[oldest[0]]
            if self.seen(rid, t):
                return False
            self._expiry.pop(rid, None)
            self._expiry[rid] = t + self.window_ms
            return True
