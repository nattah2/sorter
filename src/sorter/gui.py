#!/usr/bin/env python3


import sys
import os
from pathlib import Path
from PyQt6 import QtCore
from PyQt6.QtGui import QPixmap, QFont, QPalette, QColor
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QMainWindow, QApplication, QLabel, 
                             QVBoxLayout, QWidget, QPushButton, 
                             QFileDialog, QHBoxLayout, QScrollArea,
                             QGridLayout, QStackedWidget, QSizePolicy, QToolBar, QMenu)
from PyQt6.QtMultimedia import QSoundEffect
# import pathlib
from typing import List
import sorter.style
import sorter.core

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.title = "Image Viewer"
        self.setWindowTitle(self.title)
        self.setGeometry(100, 100, 900, 700)

        main_widget = QWidget()
        parent_layout = QVBoxLayout()

        load_file = QPushButton("Load file")
        button2 = QPushButton("Reset")
        prev_file = QPushButton("Previous File")
        next_file = QPushButton("Next File")
        load_file.clicked.connect(self.open_file_diaog)
        prev_file.clicked.connect(self.navigate_back)
        next_file.clicked.connect(self.navigate_forward)

        self.image = QLabel(self)
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image.setScaledContents(False)          # we'll scale manually
        self.image.setMinimumSize(320, 320)
        # self.image.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # self.image.setBackgroundRole(QPalette.base())  # helps see bounds in dark mode
        self.image.setMinimumSize(400, 400)  # Minimum size
        self.image.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        self.load_image(Path("cat.jpg"))
        self.name_label = QLabel("This is a cat")

        self.side_panel_layout = QVBoxLayout()
        # self.side_panel_layout.addWidget(button)
        self.side_panel_layout.addWidget(button2)

        top_panel_layout = QHBoxLayout()
        top_panel_layout.addLayout(self.side_panel_layout)
        top_panel_layout.addWidget(self.image, stretch=3)


        bottom_panel_layout = QHBoxLayout()
        bottom_panel_layout.addWidget(prev_file)
        bottom_panel_layout.addWidget(load_file)
        bottom_panel_layout.addWidget(next_file)
        parent_layout.addLayout(top_panel_layout)
        parent_layout.addLayout(bottom_panel_layout)

        main_widget.setLayout(parent_layout)
        self.setCentralWidget(main_widget)

        self._set_defaults()
        # self.style_myself()

    def _set_defaults(self):
        self.working_filelist = []
        self.move_directories = ["Test1", "Test2"]
        # self.selected_files = None
        self.refresh_move_directories()
        self.file_index = 0

        toolbar = QToolBar("My main toolbar")
        menuBar = self.menuBar() 

        # Add menus to the menu bar
        self.fileMenu = menuBar.addMenu("&Add Folder") # Ampersand adds a keyboard shortcut (Alt+F)
        self.editMenu = menuBar.addMenu("&Delete Folder")
        # self.helpMenu = menuBar.addMenu("&Help")

    # TODO MOVE THIS OUT 
    def filter_by_extensions(self, FileList : List[Path], ExtensionList: List[str]):
        """
        Filters by extension... naturally.
        """
        return list(filter(lambda myFile: myFile.suffix in ExtensionList, FileList))
        
    def open_file_diaog(self):
        FileDialog = QFileDialog(self)
        FileDialog.setWindowTitle("Open File")
        FileDialog.setFileMode(QFileDialog.FileMode.ExistingFile)
        FileDialog.setViewMode(QFileDialog.ViewMode.Detail)

        if FileDialog.exec():
            self.selected_files = FileDialog.selectedFiles()
            print("Selected File:", self.selected_files[0])
            self.working_filelist = list(sorter.core.enumerateDirectory(Path(self.selected_files[0]).parent)) # TODO FIX THIS
            # filtered_list = list(filter(lambda x: 2 == 0, self.working_filelist))
            self.load_image(Path(self.selected_files[0]))
            for n in self.working_filelist:
                print(n)

    def on_click(self):
        print("Button clicked!")
        self.name_label.setText("I love women")

    def set_directory(self, folder: Path):
        pass

    def load_image(self, image: Path):
        if not image.exists():
            return False
        self.main_display_image = QPixmap(str(image))
        self.image.setPixmap(self.main_display_image)
        # self.image.setScaledContents(True) #
        self.image.setScaledContents(False)
        self.image.setPixmap(self.main_display_image.scaled(
            self.image.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        ))
        self.main_display_image.scaled(192, 192)
        self.image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return True #???

    def navigate_back(self):
        self.navigate(-1)

    def navigate_forward(self):
        self.navigate(+1)

    def navigate(self, index_delta: int):
        if self.working_filelist == None or len(self.working_filelist) == 0:
            QApplication.beep()
            return

        MAX_ATTEMPTS = 100  # Absolute safety limit
        attempts = 0

        self.file_index = (self.file_index + index_delta) % len(self.working_filelist)

        while not self.load_image(self.working_filelist[self.file_index]):
            self.file_index = (self.file_index + 1) % len(self.working_filelist)
            attempts += 1
            if attempts >= len(self.working_filelist) or attempts >= MAX_ATTEMPTS:
                print("ERROR: Could not load any valid images")
                return

    def refresh_move_directories(self):
        for n in self.move_directories:
            self.side_panel_layout.addWidget(QPushButton(n))
        # self.side_panel_layout.addStretch()  # Push buttons to top, add spacing below
            
    def add_directory(self, new_dir: str):
        self.move_directories.append(new_dir)

    def style_myself(self):
        sorter.style.load_custom_font("texgyreschola-regular.otf")
        self.setFont(QFont("TeX Gyre Schola", 12))
        self.setStyleSheet("""
            QPushButton {
                font-size: 14px;
                padding: 10px 20px;
                border-radius: 25px;
                background-color: #4CAF50;
                color: red;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)

def SpawnWindow():
    app = QApplication(sys.argv)
    # app.setFont(QFont("TeX Gyre Schola", 12)) # HEY FIX THIS!
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    # TODO This doesn't work. catch sigint, priority [#C]
    try:
        print("Press Ctrl+C to exit the loop.")
        SpawnWindow()
    except KeyboardInterrupt:
        print("\nKeyboardInterrupt caught. Performing cleanup and exiting.")
        sys.exit(0)
    
