from abc import ABC, abstractmethod
from datetime import datetime
import argparse
import hashlib
import logging
import os
import pathlib
from pathlib import Path

CONFIG_DIR = pathlib.Path("~/.config/Sorter/").expanduser()
os.makedirs(CONFIG_DIR, exist_ok=True)
history_file = f"${CONFIG_DIR}/history.log"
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

def enumerateDirectory(directory: Path, include_dirs: bool = False):
    """Generator yielding paths, memory efficient."""
    pattern = '*' if include_dirs else '*.*'
    yield from directory.rglob(pattern)

def getMimeType(filename):
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type

if __name__ == "__main__":
    pass
