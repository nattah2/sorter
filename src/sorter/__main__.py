import os
import pathlib
import mimetypes
import hashlib
import logging
from typing import Callable, List
from abc import ABC, abstractmethod
import json
from datetime import datetime
import shutil
import argparse
import sqlite3
from dataclasses import dataclass
from typing import Optional, Literal
from pathlib import Path
import sorter.gui
import sorter.gui2

config_dir = pathlib.Path("~/.config/Sorter/").expanduser()
os.makedirs(config_dir, exist_ok=True)
history_file = f"${config_dir}/history.log"
history_log = []
parser = argparse.ArgumentParser(
            prog='Sorter',
            description='What the program does',
            epilog='Text at the bottom of help')
parser.add_argument('-v', '--verbose',
                    action='store_true')  # on/off flag
parser.add_argument('-g', '--gui',
                    action='store_true')  # on/off flag
parser.add_argument('-2', '--gui2',
                    action='store_true')  # on/off flag
args = parser.parse_args()


def hash_file(filename, algorithm="sha256"):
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
    def from_path(cls, path: str):
        file_hash = hash_file(path)
        mimetype, encoding = mimetypes.guess_type(path)
        size = file_path.stat().st_size
        mtime = os.path.getmtime(path)
        return FileEntry(
            path,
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
    appendHistory(source, dest, "move", )

def writeHistory(content):
    with open(history_file, 'a') as file:
        file.write(content)

def iterateOverDirectory(directory, callback: Callable[[str], None]):
    for root, dirs, files in os.walk(directory):
            full_paths = [os.path.join(root, f) for f in files]
            for f in full_paths:
                callback(f)

def get_mime_type(filename):
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type

if __name__ == "__main__":
    if args.gui:
        sorter.gui.SpawnWindow()

    if args.gui2:
        sorter.gui2.SpawnWindow()
        
    x : Callable[[str], None] = lambda f: print(f"{f} : {get_mime_type(f)}") if f.endswith('py') else None
    iterateOverDirectory(".", x)




