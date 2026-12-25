import os
import sqlite3
import threading
from config import Config

_init_lock = threading.Lock()
_initialized_paths: set[str] = set()


def get_connection(db_path: str = None, ensure_schema: bool = True) -> sqlite3.Connection:
    path = os.path.abspath(db_path or Config.DB_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    conn = sqlite3.connect(path, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")

    if ensure_schema and path not in _initialized_paths:
        with _init_lock:
            if path not in _initialized_paths:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='users'"
                ).fetchone()
                if row is None:
                    conn.close()
                    from database.models import init_db
                    init_db(path)
                    conn = sqlite3.connect(path, timeout=15)
                    conn.row_factory = sqlite3.Row
                    conn.execute("PRAGMA foreign_keys = ON;")
                _initialized_paths.add(path)
    return conn
