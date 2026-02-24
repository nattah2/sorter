#!/usr/bin/env python3

from dataclasses import dataclass
from typing import Optional, Literal
from pathlib import Path
from core import hashFile
import mimetypes
import os 
from datetime import datetime

@dataclass
class FileEntry:
    path: Path
    file_hash: str
    mime_type: Optional[str]
    size: int
    mtime: datetime  

    
    @classmethod
    def fromString(cls, path: str):
        file_path = Path(path)
        if not file_path.exists:
            raise FileNotFoundError
        file_hash = hashFile(path)
        mimetype, encoding = mimetypes.guess_type(path)
        size = os.stat(file_path).st_size
        mtime = os.path.getmtime(path)
        # mtime = datetime.fromtimestamp(os.path.getmtime(path))
        return FileEntry(
            Path(path),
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
