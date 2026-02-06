#!/usr/bin/env python3

import sqlite3
from core import config_dir
DB_PATH = config_dir / "history.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL CHECK(action IN ('move', 'trash', 'restore')),
            timestamp TEXT NOT NULL,
            source TEXT NOT NULL,
            dest TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            mime_type TEXT,
            undone INTEGER NOT NULL DEFAULT 0
        );
        """)


def record_history(entry: HistoryEntry):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO history (
                action, timestamp, source, dest, file_hash, mime_type, undone
            )
            VALUES (?, ?, ?, ?, ?, ?, 0)
            """,
            (
                entry.action,
                entry.timestamp.isoformat(),
                str(entry.source),
                str(entry.dest),
                entry.file_hash,
                entry.mime_type,
            )
        )
