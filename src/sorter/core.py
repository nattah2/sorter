from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Iterator, Optional, Union, Literal
import argparse
import hashlib
import json
import logging
import mimetypes
import os
import pathlib
import shutil
import sqlite3

config_dir = pathlib.Path("~/.config/Sorter/").expanduser()
os.makedirs(config_dir, exist_ok=True)
history_file = f"${config_dir}/history.log"
history_log = []
parser = argparse.ArgumentParser(
            prog='Sorter',
            description='What the program does',
            epilog='Text at the bottom of help')


def hashFile(filename, algorithm="sha256"):
    """Calculates the hash of a file."""
    try:
        with open(filename, "rb") as f:
            digest = hashlib.file_digest(f, algorithm)
        return digest.hexdigest()
    except FileNotFoundError:
        return "File not found"

@dataclass
class FileEntry:
    path: pathlib.Path
    file_hash: str
    mime_type: Optional[str]
    size: int
    mtime: float  # TODO Check the type here.
    
    @classmethod
    def fromPathr(cls, path: str):
        file_path = pathlib.Path(path)
        file_hash = hashFile(path)
        mimetype, encoding = mimetypes.guess_type(path)
        size = os.stat(file_path).st_size
        mtime = os.path.getmtime(path)
        return FileEntry(
            pathlib.Path(path),
            file_hash,
            mimetype,
            size,
            mtime
        ) 

@dataclass
class HistoryEntry:
    action: Literal["move", "trash", "restore"]  
    timestamp: datetime
    source: Path
    dest: Path
    file_hash: str
    mime_type: Optional[str]

def appendHistory(fileObj: FileEntry, dest, action="move"):
    entry = HistoryEntry(
        action    = action,
        timestamp = datetime.now(),
        source    = fileObj.path,
        dest      = dest,
        file_hash = fileObj.file_hash,
        mime_type = fileObj.mime_type
    )

def move(source, dest):
    shutil.move(source, dest)
    appendHistory(source, dest, "move")

def undoMover(history: HistoryEntry):
    move(source=history.dest, dest=history.source)

def writeHistory(content):
    with open(history_file, 'a') as file:
        file.write(content)

# def iterateOverDirectory(directory, callback: Callable[[str], None]):
#     for root, dirs, files in os.walk(directory):
#             full_paths = [os.path.join(root, f) for f in files]
#             for f in full_paths:
#                 callback(f)
# x : Callable[[str], None] = lambda f: print(f"{f} : {getMimeType(f)}")
# iterateOverDirectory(".", x)

def enumerateDirectory(directory: Path, include_dirs: bool = False):
    """Generator yielding paths, memory efficient."""
    pattern = '*' if include_dirs else '*.*'
    yield from directory.rglob(pattern)

        
def getMimeType(filename):
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type

if __name__ == "__main__":
    enumerateDirectory()
