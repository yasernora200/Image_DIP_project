import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QLabel, QScrollArea, QGroupBox, QMenu, QAction,
    QDialog, QCheckBox, QDialogButtonBox,QInputDialog
)
from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt
from matplotlib import pyplot as plt
from scipy import stats

class ImageProcessorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎨 Image Processing GUI")
        self.setGeometry(100, 100, 1000, 700)
        self.image = None

        self.setStyleSheet("""
            QWidget {
                background-color: #f0f4f8;
                font-family: "Segoe UI";
                font-size: 14px;
            }

            QPushButton {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #1976d2, stop:1 #0d47a1);
                color: white;
                border-radius: 15px;
                padding: 10px 20px;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #1565c0;
                transition: background-color 0.3s, transform 0.3s;
            }

            QPushButton:hover {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #1565c0, stop:1 #0d47a1);
                transform: scale(1.05);
            }

            QPushButton:pressed {
                background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 #0d47a1, stop:1 #1976d2);
                transform: scale(0.95);
            }

            QLabel {
                font-size: 16px;
                padding: 5px;
                color: #333;
            }

            QGroupBox {
                font-weight: bold;
                font-size: 15px;
                border: 1px solid #ccc;
                border-radius: 10px;
                margin-top: 10px;
            }

            QGroupBox:title {
                subcontrol-origin: margin;
                left: 10px;
                top: 5px;
            }

            QMenu {
                background-color: #ffffff;
                border: 1px solid #ccc;
            }

            QMenu::item {
                background-color: transparent;
                padding: 6px 25px;
                color: #333;
            }

            QMenu::item:selected {
                background-color: #e3f2fd;
                color: #0d47a1;
            }
        """)


        main_layout = QHBoxLayout()
        self.setLayout(main_layout)

        button_panel = QVBoxLayout()
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_widget.setLayout(scroll_layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)

        self.label = QLabel("📂 Please upload an image")
        self.label.setAlignment(Qt.AlignCenter)
        button_panel.addWidget(self.label)

        btn_upload = QPushButton("Upload Image")
        btn_upload.clicked.connect(self.load_image)
        button_panel.addWidget(btn_upload)

        self.operations = {
            "🪮 Point Operations": [
                ("Addition", self.Addition_operation),
                ("Subtraction", self.Subtraction_operation),
                ("Division", self.division_operation),
                ("Complement", self.complement_image),
            ],
            "📊 Histogram": [
                ("Histogram Stretching", self.histogram_stretching),
                ("Histogram Equalization", self.histogram_equalization),
            ],
            "🛠 Image Restoration": self.create_restoration_menu,
            "🌟 Color Image Operation": self.create_color_ops_menu,
            "🧠 Neighborhood Processing": self.create_neighborhood_menu,
            "🧫 Image Segmentation": self.create_segmentation_menu,
            "📐 Edge Detection": [
                ("Sobel Detector", self.sobel_detector)
                ],
            "🧬 Mathematical Morphology": self.create_morphology_menu
        }

        for group_name, ops in self.operations.items():
            group_box = QGroupBox(group_name)
            group_layout = QVBoxLayout()
            group_button = QPushButton(group_name)

            if callable(ops):
                menu = ops()
            else:
                menu = QMenu(group_button)
                for op_name, func in ops:
                    action = QAction(op_name, self)
                    action.triggered.connect(func)
                    menu.addAction(action)

            group_button.setMenu(menu)
            group_layout.addWidget(group_button)
            group_box.setLayout(group_layout)
            scroll_layout.addWidget(group_box)

        button_panel.addWidget(scroll_area)
        main_layout.addLayout(button_panel, 40)

        self.right_background = QLabel()
        self.right_background.setAlignment(Qt.AlignCenter)
        self.right_background.setStyleSheet("""
            background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
                stop:0 #e3f2fd, stop:1 #bbdefb);
            border-radius: 10px;
            padding: 5px;
        """)
        main_layout.addWidget(self.right_background, 60)

    def load_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.image = cv2.imread(path)
            self.label.setText("✅ Image Loaded Successfully!")
            self.right_background.setPixmap(QPixmap(path).scaled(600, 600, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def show_images(self, img1, img2, title1="Original", title2="Result"):
        plt.figure(figsize=(10, 4))
        plt.subplot(1, 2, 1)
        plt.imshow(cv2.cvtColor(img1, cv2.COLOR_BGR2RGB))
        plt.title(title1)
        plt.axis('off')

        plt.subplot(1, 2, 2)
        plt.imshow(cv2.cvtColor(img2, cv2.COLOR_BGR2RGB))
        plt.title(title2)
        plt.axis('off')

        plt.tight_layout()
        plt.show()

    # ========== Create Morphology Menu ==========
    def create_morphology_menu(self):
        menu = QMenu()
        
        # Individual operations
        operations = [
            ("🔵 Dilation", lambda: self.morphology_operation("dilation")),
            ("🔴 Erosion", lambda: self.morphology_operation("erosion")),
            ("🟢 Opening", lambda: self.morphology_operation("opening")),
            ("🟡 Closing", lambda: self.morphology_operation("closing")),
            ("🔷 Internal Boundary", lambda: self.morphology_operation("internal_boundary")),
            ("🔶 External Boundary", lambda: self.morphology_operation("external_boundary")),
            ("⭐ Morphological Gradient", lambda: self.morphology_operation("gradient")),
            ("📋 Open Morphology Window", self.open_morphology_window)
        ]
        
        for name, func in operations:
            action = QAction(name, self)
            action.triggered.connect(func)
            menu.addAction(action)
            
        return menu

    def morphology_operation(self, operation):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
            
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        
        if operation == "dilation":
            result = self.manual_dilate(binary, kernel)
        elif operation == "erosion":
            result = self.manual_erode(binary, kernel)
        elif operation == "opening":
            result = self.manual_opening(binary, kernel)
        elif operation == "closing":
            result = self.manual_closing(binary, kernel)
        elif operation == "internal_boundary":
            result = self.internal_boundary(binary, kernel)
        elif operation == "external_boundary":
            result = self.external_boundary(binary, kernel)
        elif operation == "gradient":
            result = self.morphological_gradient(binary, kernel)
        
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), 
                        cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
                        f"Original Binary", f"{operation.title()}")

    # ========== Mathematical Morphology Window ==========
    def open_morphology_window(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
            
        dialog = QDialog(self)
        dialog.setWindowTitle("🧬 Mathematical Morphology")
        dialog.resize(600, 500)

        main_layout = QVBoxLayout(dialog)

        # Preview area
        preview_layout = QHBoxLayout()
        
        self.morph_original_label = QLabel("Original Image")
        self.morph_original_label.setAlignment(Qt.AlignCenter)
        self.morph_original_label.setStyleSheet("border: 1px solid gray;")
        self.morph_original_label.setMinimumSize(200, 150)
        
        self.morph_preview_label = QLabel("Preview")
        self.morph_preview_label.setAlignment(Qt.AlignCenter)
        self.morph_preview_label.setStyleSheet("border: 1px solid gray;")
        self.morph_preview_label.setMinimumSize(200, 150)
        
        preview_layout.addWidget(self.morph_original_label)
        preview_layout.addWidget(self.morph_preview_label)
        main_layout.addLayout(preview_layout)

        # Show original image
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        self.morph_binary = binary
        
        # Convert to QPixmap and display original
        height, width = binary.shape
        q_image = QImage(binary.data, width, height, width, QImage.Format_Grayscale8)
        pixmap = QPixmap.fromImage(q_image).scaled(200, 150, Qt.KeepAspectRatio)
        self.morph_original_label.setPixmap(pixmap)
        
        # Initialize preview image
        self.preview_image = None
        
        # Buttons for operations
        operations = [
            ("🔵 Dilation", lambda: self.preview_morph_operation("dilation")),
            ("🔴 Erosion", lambda: self.preview_morph_operation("erosion")),
            ("🟢 Opening", lambda: self.preview_morph_operation("opening")),
            ("🟡 Closing", lambda: self.preview_morph_operation("closing")),
            ("🔷 Internal Boundary", lambda: self.preview_morph_operation("internal_boundary")),
            ("🔶 External Boundary", lambda: self.preview_morph_operation("external_boundary")),
            ("⭐ Morphological Gradient", lambda: self.preview_morph_operation("gradient"))
        ]

        for name, func in operations:
            btn = QPushButton(name)
            btn.setMinimumHeight(40)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2196F3;
                    color: white;
                    font-weight: bold;
                    border-radius: 8px;
                    padding: 8px;
                }
                QPushButton:hover {
                    background-color: #1976D2;
                }
            """)
            btn.clicked.connect(func)
            main_layout.addWidget(btn)

        # Apply and Cancel buttons
        button_layout = QHBoxLayout()
        apply_btn = QPushButton("✅ Apply")
        apply_btn.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        apply_btn.clicked.connect(lambda: self.apply_morph_filter(dialog))
        
        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.setStyleSheet("background-color: #f44336; color: white; padding: 10px;")
        cancel_btn.clicked.connect(dialog.close)
        
        button_layout.addWidget(apply_btn)
        button_layout.addWidget(cancel_btn)
        main_layout.addLayout(button_layout)

        dialog.exec_()

    def preview_morph_operation(self, operation):
        if self.morph_binary is None:
            return
            
        kernel = np.ones((3, 3), dtype=np.uint8)
        
        if operation == "dilation":
            result = self.manual_dilate(self.morph_binary, kernel)
        elif operation == "erosion":
            result = self.manual_erode(self.morph_binary, kernel)
        elif operation == "opening":
            result = self.manual_opening(self.morph_binary, kernel)
        elif operation == "closing":
            result = self.manual_closing(self.morph_binary, kernel)
        elif operation == "internal_boundary":
            result = self.internal_boundary(self.morph_binary, kernel)
        elif operation == "external_boundary":
            result = self.external_boundary(self.morph_binary, kernel)
        elif operation == "gradient":
            result = self.morphological_gradient(self.morph_binary, kernel)
        
        self.preview_image = result
        
        # Update preview label
        height, width = result.shape
        q_image = QImage(result.data, width, height, width, QImage.Format_Grayscale8)
        pixmap = QPixmap.fromImage(q_image).scaled(200, 150, Qt.KeepAspectRatio)
        self.morph_preview_label.setPixmap(pixmap)

    def apply_morph_filter(self, dialog):
        if self.preview_image is not None:
            self.show_images(cv2.cvtColor(self.morph_binary, cv2.COLOR_GRAY2BGR), 
                           cv2.cvtColor(self.preview_image, cv2.COLOR_GRAY2BGR))
        dialog.close()

    # ========== Helper Functions for Morphology ==========
    def manual_dilate(self, gray, kernel):
        h, w = gray.shape
        kh, kw = kernel.shape
        pad_h, pad_w = kh // 2, kw // 2
        padded = np.pad(gray, ((pad_h, pad_h), (pad_w, pad_w)), mode='constant', constant_values=0)
        output = np.zeros_like(gray)
        for i in range(h):
            for j in range(w):
                region = padded[i:i+kh, j:j+kw]
                if np.any(region & kernel*255):
                    output[i, j] = 255
        return output

    def manual_erode(self, gray, kernel):
        h, w = gray.shape
        kh, kw = kernel.shape
        pad_h, pad_w = kh // 2, kw // 2
        padded = np.pad(gray, ((pad_h, pad_h), (pad_w, pad_w)), mode='constant', constant_values=0)
        output = np.zeros_like(gray)
        for i in range(h):
            for j in range(w):
                region = padded[i:i+kh, j:j+kw]
                if np.array_equal(region & kernel*255, kernel*255):
                    output[i, j] = 255
        return output

    def manual_opening(self, gray, kernel):
        return self.manual_dilate(self.manual_erode(gray, kernel), kernel)

    def manual_closing(self, gray, kernel):
        return self.manual_erode(self.manual_dilate(gray, kernel), kernel)

    def internal_boundary(self, gray, kernel):
        return cv2.subtract(gray, self.manual_erode(gray, kernel))

    def external_boundary(self, gray, kernel):
        return cv2.subtract(self.manual_dilate(gray, kernel), gray)

    def morphological_gradient(self, gray, kernel):
        return cv2.subtract(self.manual_dilate(gray, kernel), self.manual_erode(gray, kernel))

    # ========== Placeholder functions for missing operations ==========
    def Addition_operation(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Addition operation called")

    def Subtraction_operation(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Subtraction operation called")

    def division_operation(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Division operation called")

    def complement_image(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Complement operation called")

    def histogram_stretching(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Histogram stretching called")

    def histogram_equalization(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Histogram equalization called")

    def sobel_detector(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        # Add your implementation here
        print("Sobel detector called")

    def create_restoration_menu(self):
        menu = QMenu()
        action = QAction("Restoration Placeholder", self)
        action.triggered.connect(lambda: print("Restoration menu"))
        menu.addAction(action)
        return menu

    def create_color_ops_menu(self):
        menu = QMenu()
        action = QAction("Color Ops Placeholder", self)
        action.triggered.connect(lambda: print("Color ops menu"))
        menu.addAction(action)
        return menu

    def create_neighborhood_menu(self):
        menu = QMenu()
        action = QAction("Neighborhood Placeholder", self)
        action.triggered.connect(lambda: print("Neighborhood menu"))
        menu.addAction(action)
        return menu

    def create_segmentation_menu(self):
        menu = QMenu()
        action = QAction("Segmentation Placeholder", self)
        action.triggered.connect(lambda: print("Segmentation menu"))
        menu.addAction(action)
        return menu

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageProcessorApp()
    window.show()
    sys.exit(app.exec_())