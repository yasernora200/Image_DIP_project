import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QLabel, QScrollArea, QGroupBox, QMenu, QAction,
    QDialog, QCheckBox, QDialogButtonBox,QInputDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                           QRadioButton, QSlider, QGroupBox, QDialogButtonBox, 
                           QFrame,QSpinBox,QButtonGroup,QDockWidget,QSpinBox, QGridLayout
)

from PyQt5.QtGui import QPixmap, QImage
from PyQt5.QtCore import Qt
from matplotlib import pyplot as plt
from scipy import stats

from PyQt5.QtWidgets import (
    QAction, QFileDialog, QLabel, QVBoxLayout, QHBoxLayout, 
    QWidget, QPushButton, QComboBox, QMenu, QDockWidget, QGroupBox, 
    
)


class ImageProcessorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎨 Image Processing GUI - by Nourhan Yasir")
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
                ("Subtraction", self.Addition_operation),
                ("Division", self.Addition_operation),
                ("Complement", self.Addition_operation),
            ],
            "📊 Histogram": [
                ("Histogram Stretching", self.Addition_operation),
                ("Histogram Equalization", self.Addition_operation),
            ],
            "🛠 Image Restoration": self.Addition_operation,
            "🌟 Color Image Operation": self.Addition_operation,
            "🧠 Neighborhood Processing": self.Addition_operation,
            "🧫 Image Segmentation": self.Addition_operation,
            "📐 Edge Detection": [
                ("Sobel Detector", self.Addition_operation)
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
                stop:0 #e3f2fd, stop:1 #bbdefb);  /* تدرج لوني احترافي */
            border-radius: 10px;  /* إضافة حواف مستديرة للـ QLabel */
            padding: 5px;  /* إضافة مساحة حول الصورة */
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
        
    
    
    def Addition_operation(self):
        if self.image is None:
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Image Enhancement")
        dialog.setMinimumWidth(400)
        dialog.setStyleSheet("""
            QDialog {
                background-color: #f5f5f7;
                border-radius: 10px;
            }
            QLabel {
                color: #333333;
                font-size: 14px;
                font-weight: bold;
            }
            QRadioButton {
                color: #333333;
                font-size: 13px;
                padding: 5px;
            }
            QPushButton {
                background-color: #4285f4;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3367d6;
            }
        """)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("Brightness Enhancement")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #333333;")
        layout.addWidget(title)

        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        layout.addWidget(separator)

        # Mode selection
        mode_group_box = QGroupBox("Select Mode")
        mode_layout = QVBoxLayout(mode_group_box)
        gray_radio = QRadioButton("Grayscale")
        rgb_radio = QRadioButton("RGB Color")
        gray_radio.setChecked(True)
        mode_layout.addWidget(gray_radio)
        mode_layout.addWidget(rgb_radio)
        layout.addWidget(mode_group_box)

        # Brightness value
        value_group_box = QGroupBox("Brightness Value")
        value_layout = QVBoxLayout(value_group_box)
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, 255)
        slider.setValue(50)
        value_display = QLabel("50")
        value_display.setAlignment(Qt.AlignCenter)
        value_display.setStyleSheet("font-size: 16px; font-weight: bold; color: #4285f4;")
        value_layout.addWidget(slider)
        value_layout.addWidget(value_display)
        layout.addWidget(value_group_box)

        # Preview
        preview_label = QLabel("Preview")
        preview_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(preview_label)

        preview_image = QLabel()
        preview_image.setAlignment(Qt.AlignCenter)
        preview_image.setMinimumHeight(150)
        preview_image.setStyleSheet("border: 1px solid #cccccc; background-color: #eeeeee;")
        layout.addWidget(preview_image)

        # Optional Blending Section
        blend_separator = QFrame()
        blend_separator.setFrameShape(QFrame.HLine)
        blend_separator.setFrameShadow(QFrame.Sunken)
        layout.addWidget(blend_separator)

        blend_group_box = QGroupBox("Optional: Blend with Another Image")
        blend_layout = QVBoxLayout(blend_group_box)
        blend_button = QPushButton("Select Image to Blend")
        blend_button.setStyleSheet("background-color: #27ae60;")
        blend_path_label = QLabel("No image selected")
        blend_path_label.setStyleSheet("color: #777777; font-style: italic;")

        blend_alpha_slider = QSlider(Qt.Horizontal)
        blend_alpha_slider.setRange(0, 100)
        blend_alpha_slider.setValue(50)
        blend_alpha_label = QLabel("Alpha: 0.5")
        blend_alpha_label.setAlignment(Qt.AlignCenter)

        blend_image = [None]

        def load_blend_image():
            file_path, _ = QFileDialog.getOpenFileName(dialog, "Select Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
            if file_path:
                img = cv2.imread(file_path)
                if img is not None:
                    blend_image[0] = cv2.resize(img, (self.image.shape[1], self.image.shape[0]))
                    blend_path_label.setText(f"Loaded: {file_path.split('/')[-1]}")
                    update_preview()

        def update_alpha_label():
            alpha = blend_alpha_slider.value() / 100
            blend_alpha_label.setText(f"Alpha: {alpha:.2f}")
            update_preview()

        blend_button.clicked.connect(load_blend_image)
        blend_alpha_slider.valueChanged.connect(update_alpha_label)

        blend_layout.addWidget(blend_button)
        blend_layout.addWidget(blend_path_label)
        blend_layout.addWidget(blend_alpha_label)
        blend_layout.addWidget(blend_alpha_slider)
        layout.addWidget(blend_group_box)

        # Update preview
        def update_preview():
            value = slider.value()
            value_display.setText(str(value))

            if self.image is not None:
                small_img = cv2.resize(self.image.copy(), (200, 150))

                if gray_radio.isChecked():
                    small_img = cv2.cvtColor(small_img, cv2.COLOR_BGR2GRAY)
                    small_img = cv2.add(small_img, value)
                    small_img = cv2.cvtColor(small_img, cv2.COLOR_GRAY2BGR)
                else:
                    added_value = np.full(small_img.shape, value, dtype=np.uint8)
                    small_img = cv2.add(small_img, added_value)

                if blend_image[0] is not None:
                    small_blend = cv2.resize(blend_image[0], (200, 150))
                    alpha = blend_alpha_slider.value() / 100
                    small_img = cv2.addWeighted(small_img, 1 - alpha, small_blend, alpha, 0)

                h, w, c = small_img.shape
                qimg = QImage(small_img.data, w, h, w * c, QImage.Format_RGB888).rgbSwapped()
                preview_image.setPixmap(QPixmap.fromImage(qimg))

        slider.valueChanged.connect(update_preview)
        gray_radio.toggled.connect(update_preview)

        update_preview()

        # Buttons
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(dialog.accept)
        button_box.rejected.connect(dialog.reject)
        button_box.button(QDialogButtonBox.Ok).setText("Apply")
        button_box.button(QDialogButtonBox.Cancel).setText("Cancel")
        layout.addWidget(button_box)

        # On apply
        if dialog.exec_() == QDialog.Accepted:
            value = slider.value()
            if gray_radio.isChecked():
                gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
                result = cv2.add(gray, value)
                result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
            else:
                added_value = np.full(self.image.shape, value, dtype=np.uint8)
                result = cv2.add(self.image, added_value)

            if blend_image[0] is not None:
                alpha = blend_alpha_slider.value() / 100
                blend_resized = cv2.resize(blend_image[0], (result.shape[1], result.shape[0]))
                result = cv2.addWeighted(result, 1 - alpha, blend_resized, alpha, 0)

            self.show_images(self.image, result, "Original", "Enhanced Result")



    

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



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageProcessorApp()
    window.show()
    sys.exit(app.exec_())
