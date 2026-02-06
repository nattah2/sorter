#!/usr/bin/env python3

from pathlib import Path
from PyQt6.QtGui import QFontDatabase

def load_custom_font(filename: Path):
    try:
        fontID = QFontDatabase.addApplicationFont(f"./fonts/{str(Path)}")
        if fontID == -1:
            raise ValueError # TODO Throw a real fucking exception
        return fontID
    except ValueError:
        pass
