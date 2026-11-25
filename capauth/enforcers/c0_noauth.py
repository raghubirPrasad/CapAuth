"""C0: the broker forwards every well-formed call. The adapter still requires the broker's MAC."""
from .base import Enforcer


class NoAuth(Enforcer):
    name = "C0"

    def _reason(self, req, now_ms) -> str:
        return "OK"
