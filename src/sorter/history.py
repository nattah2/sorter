#!/usr/bin/env python3

from os import error
from shutil import Error
import sqlite3
# from Sorter.src.sorter.typedef import HistoryEntry
from core import CONFIG_DIR
from typedef import FileEntry, HistoryEntry
from datetime import datetime
# from operation import move_file
DB_PATH = CONFIG_DIR / "history.db"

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


def record_history_to_db(entry: HistoryEntry):
    try: 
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
    except sqlite3.Error as e:
        # logging.exc
        print(f"LOGGING - err: {e}")
    

def appendHistory(fileObj: FileEntry, dest, action="move"):
    entry = HistoryEntry(
        action    = action,
        timestamp = datetime.now(),
        source    = fileObj.path,
        dest      = dest,
        file_hash = fileObj.file_hash,
        mime_type = fileObj.mime_type
    )


def get_last_action():
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row  
        cursor = conn.execute(
            """
            SELECT * FROM history 
            WHERE undone = 0 
            ORDER BY id DESC LIMIT 1
            """
        )
        return cursor.fetchone()

# def undo_last_action(histObj : HistoryEntry):
#     if histObj.action == "move":
#         move_file(histObj.source, histObj.dest) 

        
    
def mark_as_undone(action_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("UPDATE history SET undone = 1 WHERE id = ?", (action_id,))
