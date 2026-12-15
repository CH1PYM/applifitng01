import sqlite3
from pathlib import Path


def connect(path: Path) -> sqlite3.Connection:
    # One connection per request; FastAPI may open it on a worker thread and use it
    # on the event loop thread, which is safe because it is never shared.
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn
