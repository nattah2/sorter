#!/usr/bin/env python3

import asyncio
import hashlib
from pathlib import Path
from typedef import FileEntry, HistoryEntry
import threading

class FileContextManager:
    def __init__(self):
        # self.task_queue = asyncio.Queue()
        # self.current_files
    
    @classmethod
    async def hashFile(cls, filepath, chunk_size=256, algorithm="sha256"):
        """Calculates the hash of a file in chunks."""
        hasher = hashlib.sha256()
        try:
            with open(filepath, "rb") as f:
                while True:
                    chunk = f.read(chunk_size)
                    hasher.update(chunk)
        except FileNotFoundError:

    # def interrupt(self, action):
    #     awaitable = asyncio.create_task(action)
    #     self.task_queue.push(awaitable)
        
    def get_last_action():
        pass

    async def undo_last_action():
        pass

    async def move_file(src: Path, dest: Path) -> HistoryEntry:
        try:
            myFile = FileEntry.fromString(src)
        except FileNotFoundError:
            pass # TODO 
        shutil.move(src, dest)

    def __exit__():
        pass


class HashWorker(QObject):
    # Signals the worker can emit
    progress = pyqtSignal(str)      # filename currently being hashed
    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, files: list[Path]):
        super().__init__()
        self.files = files

    def run(self):
        """This runs on the worker thread."""
        for f in self.files:
            try:
                self.progress.emit(f"Hashing {f.name}...")
                digest = hashlib.file_digest(open(f, "rb"), "sha256")
                self.progress.emit(f"{f.name}: {digest.hexdigest()}")
            except Exception as e:
                self.error.emit(str(e))
        self.finished.emit()
