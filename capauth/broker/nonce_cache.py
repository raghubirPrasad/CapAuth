"""Replay state with process-local or SQLite-backed persistence (SPEC §7)."""
import os
import sqlite3
import threading
from contextlib import closing
from pathlib import Path


class NonceCache:
    def __init__(self, window_ms: int, db_path: str | Path | None = None, namespace: str = "default"):
        if window_ms <= 0 or not namespace:
            raise ValueError("window_ms and namespace must be non-empty")
        self.window_ms = window_ms
        self.namespace = namespace
        self._db_path = Path(db_path) if db_path is not None else None
        self._expiry: dict[bytes, int] = {}
        self._last_t = -1
        self._lock = threading.Lock()
        if self._db_path is not None:
            # Replay state is security state, kept like secrets/: 0600 file in a folder only the owner can write (P2 §6.6).
            self._db_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            # fail closed: whoever can write the folder can unlink the file (or plant a link) and reopen consumed rids
            if self._db_path.parent.stat().st_mode & 0o022:
                raise PermissionError(f"replay state folder of {self._db_path.name} is writable by group or others; make it 0700")
            fd = os.open(self._db_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
            try:
                if os.fstat(fd).st_mode & 0o077:  # fail closed: refuse a file others can read or write, do not change it
                    raise PermissionError(f"replay state {self._db_path.name} is open to group or others; make it 0600")
            finally:
                os.close(fd)
            with closing(sqlite3.connect(self._db_path, timeout=5)) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS replay_nonces (namespace TEXT NOT NULL, rid BLOB NOT NULL, expires_ms INTEGER NOT NULL, PRIMARY KEY(namespace, rid))")
                db.execute("CREATE INDEX IF NOT EXISTS replay_expiry ON replay_nonces(namespace, expires_ms)")
                db.execute("CREATE TABLE IF NOT EXISTS replay_clock (namespace TEXT PRIMARY KEY, last_ms INTEGER NOT NULL)")

    def seen(self, rid: bytes, t: int) -> bool:
        with self._lock:
            if self._db_path is not None:
                with closing(sqlite3.connect(self._db_path, timeout=5)) as db, db:
                    db.execute("BEGIN IMMEDIATE")
                    try:
                        now = self._advance_clock(db, t)
                        row = db.execute("SELECT expires_ms FROM replay_nonces WHERE namespace=? AND rid=?", (self.namespace, rid)).fetchone()
                        db.commit()
                    except Exception:
                        db.rollback()
                        raise
                return row is not None and row[0] >= now
            return self._seen_memory(rid, t)

    def check_and_insert(self, rid: bytes, t: int) -> bool:
        """True exactly once per rid and window, also under concurrent callers."""
        with self._lock:
            if self._db_path is not None:
                with closing(sqlite3.connect(self._db_path, timeout=5)) as db, db:
                    db.execute("BEGIN IMMEDIATE")
                    try:
                        now = self._advance_clock(db, t)
                        # Limit cleanup work per request; expired rows are ignored even if cleanup lags.
                        db.execute("DELETE FROM replay_nonces WHERE namespace=? AND rid IN (SELECT rid FROM replay_nonces WHERE namespace=? AND expires_ms < ? LIMIT 256)",
                                   (self.namespace, self.namespace, now))
                        row = db.execute("SELECT expires_ms FROM replay_nonces WHERE namespace=? AND rid=?", (self.namespace, rid)).fetchone()
                        if row is not None and row[0] >= now:
                            db.commit()
                            return False
                        db.execute("INSERT INTO replay_nonces(namespace, rid, expires_ms) VALUES (?, ?, ?) ON CONFLICT(namespace, rid) DO UPDATE SET expires_ms=excluded.expires_ms",
                                   (self.namespace, rid, now + self.window_ms))
                        db.commit()
                        return True
                    except Exception:
                        db.rollback()
                        raise
            now = self._advance_memory_clock(t)
            while self._expiry and (oldest := next(iter(self._expiry.items())))[1] < now:
                del self._expiry[oldest[0]]
            if self._seen_memory(rid, now):
                return False
            self._expiry.pop(rid, None)
            self._expiry[rid] = now + self.window_ms
            return True

    def _advance_memory_clock(self, t: int) -> int:
        self._last_t = max(self._last_t, t)
        return self._last_t

    def _seen_memory(self, rid: bytes, t: int) -> bool:
        now = self._advance_memory_clock(t)
        return self._expiry.get(rid, now - 1) >= now

    def _advance_clock(self, db: sqlite3.Connection, t: int) -> int:
        row = db.execute("SELECT last_ms FROM replay_clock WHERE namespace=?", (self.namespace,)).fetchone()
        if row and t < row[0] - self.window_ms:
            # Fail closed: a rid live at the corrected time may already look expired against a clock that once ran ahead.
            raise RuntimeError("replay clock is more than one window behind the stored time")
        now = max(t, row[0]) if row else t
        db.execute("INSERT INTO replay_clock(namespace, last_ms) VALUES (?, ?) ON CONFLICT(namespace) DO UPDATE SET last_ms=excluded.last_ms", (self.namespace, now))
        return now
