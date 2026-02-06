#!/usr/bin/env python3

###############################################################################
# README: https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
###############################################################################


# Your application won't reach here until you exit and the event
# loop has stopped.

import sys
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QMainWindow, QApplication, QLabel, QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QStatusBar, QToolBar
from src.core import 

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.title = "Image Viewer"
        self.setWindowTitle(self.title)
        # self.setGeometry(100, 100, 400, 200)  # (x, y, width, height)
        central_widget = QWidget()

        image = QLabel(self)
        pixmap = QPixmap('cat.jpg')
        image.setPixmap(pixmap)

        name = QLabel("cat.jpg")
        layout = QVBoxLayout()
        layout.addWidget(image)
        layout.addWidget(name)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)
        print(self.children())

        # self.setCentralWidget(layout)
        # self.resize(pixmap.width() + name.width() + 10, pixmap.height() + name.height() + 10)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())
