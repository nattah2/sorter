#!/usr/bin/env python3

###############################################################################
# README: https://www.pythonguis.com/tutorials/pyqt6-creating-your-first-window/
###############################################################################


# Your application won't reach here until you exit and the event
# loop has stopped.
import sys
import os
from pathlib import Path
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QMainWindow, QApplication, QLabel, 
                             QVBoxLayout, QWidget, QPushButton, 
                             QFileDialog, QHBoxLayout, QScrollArea,
                             QGridLayout, QStackedWidget)

class ThumbnailLabel(QLabel):
    """Clickable thumbnail label"""
    def __init__(self, filepath, index, parent_window):
        super().__init__()
        self.filepath = filepath
        self.index = index
        self.parent_window = parent_window
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("border: 2px solid #ccc; padding: 5px;")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
    
    def mousePressEvent(self, event):
        """Handle click on thumbnail"""
        self.parent_window.select_image_from_gallery(self.index)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.title = "Image Viewer"
        self.setWindowTitle(self.title)
        self.setGeometry(100, 100, 900, 700)
        
        # State variables
        self.current_directory = None
        self.image_files = []
        self.current_index = 0
        
        # Central widget with stacked layout (to switch between viewer and gallery)
        central_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # Stacked widget to switch between views
        self.stacked_widget = QStackedWidget()
        
        # === IMAGE VIEWER (Page 0) ===
        viewer_widget = QWidget()
        viewer_layout = QVBoxLayout()
        
        # Image label with scaling
        self.image_label = QLabel("No image loaded")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(400, 400)
        self.image_label.setScaledContents(False)
        
        # Filename label
        self.name_label = QLabel("No file selected")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        viewer_layout.addWidget(self.image_label, stretch=1)
        viewer_layout.addWidget(self.name_label)
        viewer_widget.setLayout(viewer_layout)
        
        # === GALLERY VIEW (Page 1) ===
        gallery_widget = QWidget()
        gallery_main_layout = QVBoxLayout()
        
        # Scroll area for thumbnails
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        self.gallery_container = QWidget()
        self.gallery_layout = QGridLayout()
        self.gallery_layout.setSpacing(10)
        self.gallery_container.setLayout(self.gallery_layout)
        
        scroll_area.setWidget(self.gallery_container)
        gallery_main_layout.addWidget(scroll_area)
        gallery_widget.setLayout(gallery_main_layout)
        
        # Add both views to stacked widget
        self.stacked_widget.addWidget(viewer_widget)
        self.stacked_widget.addWidget(gallery_widget)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        self.prev_btn = QPushButton("← Previous")
        self.prev_btn.clicked.connect(self.previous_image)
        self.prev_btn.setEnabled(False)
        
        self.load_btn = QPushButton("Load Image")
        self.load_btn.clicked.connect(self.load_image)
        
        self.gallery_btn = QPushButton("Gallery View")
        self.gallery_btn.clicked.connect(self.toggle_gallery)
        self.gallery_btn.setEnabled(False)
        
        self.next_btn = QPushButton("Next →")
        self.next_btn.clicked.connect(self.next_image)
        self.next_btn.setEnabled(False)
        
        nav_layout.addWidget(self.prev_btn)
        nav_layout.addWidget(self.load_btn)
        nav_layout.addWidget(self.gallery_btn)
        nav_layout.addWidget(self.next_btn)
        
        # Add widgets to main layout
        main_layout.addWidget(self.stacked_widget, stretch=1)
        main_layout.addLayout(nav_layout)
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def is_subdirectory_or_parent(self, new_dir, current_dir):
        """Check if new_dir is a parent or child of current_dir"""
        if current_dir is None:
            return False
        
        new_path = Path(new_dir).resolve()
        current_path = Path(current_dir).resolve()
        
        # Check if new_dir is a parent of current_dir
        try:
            current_path.relative_to(new_path)
            return True
        except ValueError:
            pass
        
        # Check if new_dir is a child of current_dir
        try:
            new_path.relative_to(current_path)
            return True
        except ValueError:
            pass
        
        return False
    
    def collect_images_from_directory(self, directory):
        """Collect all image files from directory and subdirectories"""
        image_extensions = {'.png', '.jpg', '.jpeg', '.bmp', '.gif', '.svg'}
        images = []
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if Path(file).suffix.lower() in image_extensions:
                    images.append(os.path.join(root, file))
        
        return sorted(images)
    
    def load_image(self):
        """Open file dialog to select an image"""
        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Select Image",
            self.current_directory or "",
            "Image Files (*.png *.jpg *.jpeg *.bmp *.gif *.svg)"
        )
        if filename:
            selected_dir = os.path.dirname(filename)
            
            # Check if we need to collect images from new directory
            if not self.is_subdirectory_or_parent(selected_dir, self.current_directory):
                self.current_directory = selected_dir
                self.image_files = self.collect_images_from_directory(selected_dir)
                self.current_index = self.image_files.index(filename) if filename in self.image_files else 0
                self.build_gallery()
            else:
                # Just update the index if we're in the same directory tree
                if filename in self.image_files:
                    self.current_index = self.image_files.index(filename)
            
            # Switch to viewer mode and display
            self.stacked_widget.setCurrentIndex(0)
            self.gallery_btn.setText("Gallery View")
            self.display_current_image()
            self.update_navigation_buttons()
    
    def build_gallery(self):
        """Build thumbnail gallery from collected images"""
        # Clear existing thumbnails
        while self.gallery_layout.count():
            item = self.gallery_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Create thumbnails in grid (4 columns)
        columns = 4
        for i, filepath in enumerate(self.image_files):
            row = i // columns
            col = i % columns
            
            # Create container for thumbnail and label
            thumb_container = QWidget()
            thumb_layout = QVBoxLayout()
            thumb_layout.setContentsMargins(0, 0, 0, 0)
            
            # Create thumbnail
            thumbnail = ThumbnailLabel(filepath, i, self)
            pixmap = QPixmap(filepath)
            if not pixmap.isNull():
                scaled = pixmap.scaled(200, 200, 
                                      Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
                thumbnail.setPixmap(scaled)
                thumbnail.setFixedSize(210, 210)
            else:
                thumbnail.setText("Error")
                thumbnail.setFixedSize(210, 210)
            
            # Add filename below thumbnail
            name_label = QLabel(os.path.basename(filepath))
            name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            name_label.setWordWrap(True)
            name_label.setMaximumWidth(210)
            
            thumb_layout.addWidget(thumbnail)
            thumb_layout.addWidget(name_label)
            thumb_container.setLayout(thumb_layout)
            
            self.gallery_layout.addWidget(thumb_container, row, col)
    
    def toggle_gallery(self):
        """Switch between gallery and viewer mode"""
        if self.stacked_widget.currentIndex() == 0:
            # Switch to gallery
            self.stacked_widget.setCurrentIndex(1)
            self.gallery_btn.setText("Image View")
            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(False)
        else:
            # Switch to viewer
            self.stacked_widget.setCurrentIndex(0)
            self.gallery_btn.setText("Gallery View")
            self.update_navigation_buttons()
    
    def select_image_from_gallery(self, index):
        """Select an image from the gallery and switch to viewer"""
        self.current_index = index
        self.stacked_widget.setCurrentIndex(0)
        self.gallery_btn.setText("Gallery View")
        self.display_current_image()
        self.update_navigation_buttons()
    
    def display_current_image(self):
        """Display the current image based on current_index"""
        if not self.image_files or self.current_index >= len(self.image_files):
            self.image_label.setText("No image available")
            self.name_label.setText("Error")
            return
        
        filepath = self.image_files[self.current_index]
        pixmap = QPixmap(filepath)
        
        if pixmap.isNull():
            self.image_label.setText("Failed to load image")
            self.name_label.setText("Error")
            return
        
        # Scale pixmap to fit label while maintaining aspect ratio
        scaled_pixmap = pixmap.scaled(
            self.image_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        self.image_label.setPixmap(scaled_pixmap)
        self.name_label.setText(f"{os.path.basename(filepath)} ({self.current_index + 1}/{len(self.image_files)})")
    
    def previous_image(self):
        """Go to previous image (with looping)"""
        if not self.image_files:
            return
        
        self.current_index = (self.current_index - 1) % len(self.image_files)
        self.display_current_image()
    
    def next_image(self):
        """Go to next image (with looping)"""
        if not self.image_files:
            return
        
        self.current_index = (self.current_index + 1) % len(self.image_files)
        self.display_current_image()
    
    def update_navigation_buttons(self):
        """Enable/disable navigation buttons based on available images"""
        has_images = len(self.image_files) > 0
        self.prev_btn.setEnabled(has_images)
        self.next_btn.setEnabled(has_images)
        self.gallery_btn.setEnabled(has_images)
    
    def resizeEvent(self, event):
        """Re-scale image when window is resized"""
        super().resizeEvent(event)
        if self.stacked_widget.currentIndex() == 0:  # Only in viewer mode
            if self.image_files and self.current_index < len(self.image_files):
                self.display_current_image()

def SpawnWindow():
    app = QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    SpawnWindow()
