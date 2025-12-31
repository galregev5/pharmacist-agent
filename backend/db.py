"""Lightweight SQLite connection helper.

Use this module to open connections from the Flask app.
"""

import sqlite3
from pathlib import Path
from typing import Iterator

from backend.config import DB_PATH


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def iter_dict_rows(cursor: sqlite3.Cursor) -> Iterator[dict]:
    for row in cursor:
        yield dict(row)
