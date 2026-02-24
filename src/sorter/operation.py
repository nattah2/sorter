#!/usr/bin/env python3

from typedef import FileEntry, HistoryEntry
from pathlib import Path
import shutil

def move_file(src: Path, dest: Path) -> HistoryEntry:
    try:
        myFile = FileEntry.fromString("Meme")
    except FileNotFoundError:
        pass # TODO 
    shutil.move(src, dest)

def undo_last_action(histObj : HistoryEntry):
    if histObj.action == "move":
        move_file(histObj.source, histObj.dest)


move_file("temp", "meme")
