import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QLabel, QScrollArea, QGroupBox, QMenu, QAction,
    QDialog, QCheckBox, QDialogButtonBox,QInputDialog
)
from PyQt5.QtGui import QPixmap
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
            # "🔧 Filters": [
            #     ("Median Filter", self.median_filter),
            #     ("Average Filter", self.average_filter),
            #     ("Laplacian Filter", self.dummy_operation),
            # ],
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
        
    def dummy_operation(self):
        if self.image is not None:
            result = self.image.copy()
            self.show_images(self.image, result)

    # def Addition_operation(self):
    #     if self.image is not None:
    #         gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
    #         value, ok = QInputDialog.getInt(self, "Addition", "Enter value to add:", 50, 0, 255)
    #         if ok: 
    #             result = cv2.add(gray, value)
    #             self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))
            
            
    # def Addition_operation(self):
    #             if self.image is not None:
    #                 # اختيار الوضع (رمادي أو RGB)
    #                 mode, ok = QInputDialog.getItem(
    #                     self, "Choose Mode", "Apply Addition to:",
    #                     ["Grayscale", "RGB"], 0, False
    #                 )
    #                 if not ok:
    #                     return

    #                 value, ok = QInputDialog.getInt(self, "Addition", "Enter value to add:", 50, 0, 255)
    #                 if not ok:
    #                     return

    #                 if mode == "Grayscale":
    #                     gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
    #                     result = cv2.add(gray, value)
    #                     self.show_images(
    #                         cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
    #                         cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
    #                         "Grayscale", "Added"
    #                     )
    #                 else:  # RGB
    #                     result = cv2.add(self.image, (value, value, value, 0))
    #                     self.show_images(self.image, result, "Original RGB", "Added RGB")
    
    
    def Addition_operation(self):
        if self.image is not None:
            # اختيار الوضع: رمادي أم RGB
            mode, ok = QInputDialog.getItem(
                self, "Choose Mode", "Apply Addition to:",
                ["Grayscale", "RGB"], 0, False
            )
            if not ok:
                return

            value, ok = QInputDialog.getInt(self, "Addition", "Enter value to add:", 50, 0, 255)
            if not ok:
                return

            if mode == "Grayscale":
                gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
                result = cv2.add(gray, value)
                self.show_images(
                    cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                    cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
                    "Grayscale", f"Grayscale + {value}"
                )
            else:  # RGB
                # نكرر القيمة على نفس حجم الصورة والقنوات
                added_value = np.full(self.image.shape, value, dtype=np.uint8)
                result = cv2.add(self.image, added_value)
                self.show_images(self.image, result, "Original RGB", f"RGB + {value}")

    def Subtraction_operation(self):
        if self.image is not None:
            # اختيار الوضع: رمادي أم RGB
            mode, ok = QInputDialog.getItem(
                self, "Choose Mode", "Apply Subtraction to:",
                ["Grayscale", "RGB"], 0, False
            )
            if not ok:
                return

            value, ok = QInputDialog.getInt(self, "Subtraction", "Enter value to subtract:", 50, 0, 255)
            if not ok:
                return

            if mode == "Grayscale":
                gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
                result = cv2.subtract(gray, value)
                self.show_images(
                    cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                    cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
                    "Grayscale", f"Grayscale - {value}"
                )
            else:  # RGB
                # نطرح نفس القيمة من كل بكسل في القنوات الثلاث
                sub_value = np.full(self.image.shape, value, dtype=np.uint8)
                result = cv2.subtract(self.image, sub_value)
                self.show_images(self.image, result, "Original RGB", f"RGB - {value}")

    
    
    # def division_operation(self):
    #     if self.image is not None:
    #         value, ok = QInputDialog.getInt(self, "Enter Value for Division", "Enter a value to divide by:", 1, 1, 255, 1)
    #         if ok:
    #             result = cv2.divide(self.image, value)
    #             self.show_images(self.image, result)
    
    def division_operation(self):
        if self.image is not None:
            mode, ok = QInputDialog.getItem(
                self, "Choose Mode", "Apply Division to:",
                ["Grayscale", "RGB"], 0, False
            )
            if not ok:
                return

            value, ok = QInputDialog.getInt(self, "Division", "Enter value to divide by:", 1, 1, 255)
            if not ok:
                return

            if mode == "Grayscale":
                gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
                result = cv2.divide(gray, value)
                self.show_images(
                    cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                    cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
                    "Grayscale", f"Grayscale ÷ {value}"
                )
            else:
                result = cv2.divide(self.image, value)
                self.show_images(self.image, result, "Original RGB", f"RGB ÷ {value}")


    
    
    def complement_image(self):
        if self.image is not None:
            gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
            result = 255 - gray
            self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))
            
            
    # Changing the image lighting color (red)
    def change_red_lightning(self):
        if self.image is not None:
            increase_value, ok = QInputDialog.getInt(self, "Enter Red Increase Value", 
                                                    "Enter value to increase the red channel:", 
                                                    50, 1, 255, 1)
            
            if ok:
                B, G, R = cv2.split(self.image)
                R = np.clip(R + increase_value, 0, 255).astype(np.uint8)
                img_red_increased = cv2.merge([B, G, R])
                self.show_images(self.image, img_red_increased)
                cv2.imwrite('image_red_increased.jpg', img_red_increased)
                
                
    # Changing the image lighting color (green)
    def change_green_lightning(self):
        if self.image is not None:
            increase_value, ok = QInputDialog.getInt(self, "Enter Green Increase Value", 
                                                    "Enter value to increase the green channel:", 
                                                    50, 1, 255, 1)
            if ok:
                B, G, R = cv2.split(self.image)
                G = np.clip(G + increase_value, 0, 255).astype(np.uint8)
                img_green_increased = cv2.merge([B, G, R])
                self.show_images(self.image, img_green_increased)
                cv2.imwrite('image_green_increased.jpg', img_green_increased)


    # Changing the image lighting color (blue)
    def change_blue_lightning(self):
        if self.image is not None:
            increase_value, ok = QInputDialog.getInt(self, "Enter Blue Increase Value", 
                                                    "Enter value to increase the blue channel:", 
                                                    50, 1, 255, 1)
            if ok:
                B, G, R = cv2.split(self.image)
                B = np.clip(B + increase_value, 0, 255).astype(np.uint8)
                img_blue_increased = cv2.merge([B, G, R])
                self.show_images(self.image, img_blue_increased)
                cv2.imwrite('image_blue_increased.jpg', img_blue_increased)
                
    #swap (R,G)            
    def swap_red_green(self):
        if self.image is not None:
            B, G, R = cv2.split(self.image)
            img_swap = cv2.merge([B, R, G])
            self.show_images(self.image, img_swap)
            cv2.imwrite("image_swap_RG.jpg", img_swap)
    
    #swap (R,B)        
    def swap_red_blue(self):
        if self.image is not None:
            B, G, R = cv2.split(self.image)
            img_swap = cv2.merge([R, G, B])
            self.show_images(self.image, img_swap)
            cv2.imwrite("image_swap_RB.jpg", img_swap)
    
    #swap (G,B)        
    def swap_green_blue(self):
        if self.image is not None:
            B, G, R = cv2.split(self.image)
            img_swap = cv2.merge([G, B, R])
            self.show_images(self.image, img_swap)
            cv2.imwrite("image_swap_GB.jpg", img_swap)




    def histogram_stretching(self):
        if self.image is None:
            self.label.setText("❌ No image loaded!")
            return

        mode, ok = QInputDialog.getItem(
            self, "Choose Mode", "Apply Histogram Stretching to:",
            ["Grayscale", "RGB - Independent Channels"], 0, False
        )
        if not ok:
            return

        if mode == "Grayscale":
            gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
            low = np.min(gray)
            high = np.max(gray)
            if high > low:
                stretched_image = ((gray - low) / (high - low)) * 255
                result = stretched_image.astype(np.uint8)
            else:
                result = gray.astype(np.uint8) 
            self.show_images(
                cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                cv2.cvtColor(result, cv2.COLOR_GRAY2BGR),
                "Grayscale Original", "Grayscale Stretched"
            )
        else:  
            stretched_channels = []
            for channel in cv2.split(self.image):
                low = np.min(channel)
                high = np.max(channel)
                if high > low:
                    stretched = ((channel - low) / (high - low)) * 255
                    stretched_channels.append(stretched.astype(np.uint8))
                else:
                    stretched_channels.append(channel.astype(np.uint8)) 
            result = cv2.merge(stretched_channels)
            self.show_images(self.image, result, "Original RGB", "Stretched RGB (Independent)")
        
        
    
    
    
    def histogram_equalization(self):
            if self.image is None:
                self.label.setText("❌ No image loaded!")
                return

            mode, ok = QInputDialog.getItem(
                self, "Choose Mode", "Apply Histogram Equalization to:",
                ["Grayscale", "RGB - Independent Channels"], 0, False
            )
            if not ok:
                return

            if mode == "Grayscale":
                gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
                hist_original = cv2.calcHist([gray], [0], None, [256], [0, 256])
                cdf = hist_original.cumsum()
                cdf_m = np.ma.masked_equal(cdf, 0)
                if cdf_m.count() > 0 and (cdf_m.max() - cdf_m.min()) > 0:
                    cdf_m = (cdf_m - cdf_m.min()) * 255 / (cdf_m.max() - cdf_m.min())
                    cdf = np.ma.filled(cdf_m, 0).astype('uint8')
                    equalized = cdf[gray]
                    equalized_color = cv2.cvtColor(equalized, cv2.COLOR_GRAY2BGR)
                    self.show_images(
                        cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                        equalized_color,
                        "Grayscale Original", "Grayscale Equalized"
                    )
                else:
                    self.show_images(
                        cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                        cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR),
                        "Grayscale Original", "Grayscale Equalized (No change)"
                    )

            else:  
                equalized_channels = []
                original_channels = cv2.split(self.image)
                for i, channel in enumerate(original_channels):
                    hist_original = cv2.calcHist([channel], [0], None, [256], [0, 256])
                    cdf = hist_original.cumsum()
                    cdf_m = np.ma.masked_equal(cdf, 0)
                    if cdf_m.count() > 0 and (cdf_m.max() - cdf_m.min()) > 0:
                        cdf_m = (cdf_m - cdf_m.min()) * 255 / (cdf_m.max() - cdf_m.min())
                        cdf = np.ma.filled(cdf_m, 0).astype('uint8')
                        equalized_channels.append(cdf[channel])
                    else:
                        equalized_channels.append(channel) 

                result = cv2.merge(equalized_channels)
                self.show_images(self.image, result, "Original RGB", "Equalized RGB (Independent)")


     #average_filter  ..>linear filter
    def average_filter(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)  # تحويل الصورة إلى تدرج الرمادي
        kernel = np.ones((3, 3), np.float32) / 9
        result = cv2.filter2D(gray_image, -1, kernel)  # تطبيق الفلتر على الصورة الرمادية
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))
        

        
     #Laplacian_Filter  ..>linear filter
    def Laplacian_Filter(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)  # تحويل الصورة إلى تدرج الرمادي
        laplacian = cv2.Laplacian(gray_image, cv2.CV_64F)
        laplacian = cv2.convertScaleAbs(laplacian)  # تحويل القيم إلى نطاق مناسب
        
        # عرض الصورة الرمادية الأصلية والتأثير على الصورة الرمادية
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(laplacian, cv2.COLOR_GRAY2BGR))


        
    #Maximum   ..>non linear filter
    def Maximum(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)  # تحويل الصورة إلى تدرج الرمادي
        result = cv2.dilate(gray_image, np.ones((3, 3), np.uint8))  # تطبيق التمدد (dilation)
        
        # عرض الصورة الرمادية الأصلية والتأثير على الصورة الرمادية
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))


       
    #Minimum   ..>non linear filter
    def Minimum(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY) 
        result = cv2.erode(gray_image, np.ones((3, 3), np.uint8))  
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))


    
    #Median    ..>non linear filter
    def Median(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)  
        result = cv2.medianBlur(gray_image, 3)
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))

    
    #Mode   ..>non linear filter
    from scipy import stats 

    def Mode(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray_image = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)  
        result = self.image.copy()
        
        for i in range(1, gray_image.shape[0] - 1):
            for j in range(1, gray_image.shape[1] - 1):
                for k in range(3):  
                    neighborhood = self.image[i-1:i+2, j-1:j+2, k].flatten()
                    mode = stats.mode(neighborhood, keepdims=True)[0][0]
                    result[i, j, k] = mode  
        self.show_images(cv2.cvtColor(gray_image, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))

    #add salt and pepper noise
    def add_salt_pepper_noise(self, img, amount=0.2):
        noisy = img.copy()
        num_salt = int(amount * img.size * 0.5)
        num_pepper = int(amount * img.size * 0.5)
        coords = [np.random.randint(0, i - 1, num_salt) for i in img.shape]
        noisy[coords[0], coords[1]] = 255
        coords = [np.random.randint(0, i - 1, num_pepper) for i in img.shape]
        noisy[coords[0], coords[1]] = 0
        return noisy


        
     #average filter ..>salt and pepper noise
    def average_filter_snp(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        noisy = self.add_salt_pepper_noise(gray)
        result = cv2.blur(noisy, (3, 3))
        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))
   
        
    #median filter    ..>salt and pepper noise   
    def median_filter_snp(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        noisy = self.add_salt_pepper_noise(gray)
        result = cv2.medianBlur(noisy, 3)
        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))


      
    #an outlier method   ..>salt and pepper noise   
    def outlier_filter_snp(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        noisy = self.add_salt_pepper_noise(gray)
        result = noisy.copy()

        for i in range(1, noisy.shape[0] - 1):
            for j in range(1, noisy.shape[1] - 1):
                if noisy[i, j] == 0 or noisy[i, j] == 255:
                    local = noisy[i-1:i+2, j-1:j+2].flatten()
                    non_outliers = local[(local != 0) & (local != 255)]
                    if len(non_outliers) > 0:
                        result[i, j] = int(np.mean(non_outliers))

        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))

    
    #add gaussian noise
    def add_gaussian_noise(self, image, mean=0, std=20):
        noise = np.random.normal(mean, std, image.shape).astype(np.float32)
        noisy = image.astype(np.float32) + noise
        noisy = np.clip(noisy, 0, 255)
        return noisy.astype(np.uint8)



    # #image averaging ..>Guassian noise
    def image_averaging(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        noisy_images = [self.add_gaussian_noise(gray) for _ in range(4)]
        average = np.mean([img.astype(np.float32) for img in noisy_images], axis=0)
        average = np.uint8(np.clip(average, 0, 255))
        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(average, cv2.COLOR_GRAY2BGR))

     #average filter ..>gaussian noise
    def average_filter_gaussian(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        noisy = self.add_gaussian_noise(gray)
        avg_filtered = cv2.blur(noisy, (3, 3))
        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(avg_filtered, cv2.COLOR_GRAY2BGR))
        
    
        # 1. Basic Global Thresholding
    def threshold_basic(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, result = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))

    # # 2. Otsu's Automatic Thresholding
    # def threshold_otsu(self):
    #     if self.image is None:
    #         self.label.setText("❌ No image loaded.")
    #         return
    #     gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
    #     _, result = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    #     self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))
    
    def threshold_otsu(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape

        # تقسيم الصورة إلى 4 أجزاء أفقياً
        step = width // 4
        parts = [gray[:, i*step:(i+1)*step] for i in range(4)]

        result_parts = []
        for part in parts:
            _, thresh_part = cv2.threshold(part, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            result_parts.append(thresh_part)

        # دمج الأجزاء أفقياً
        result = np.concatenate(result_parts, axis=1)

        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))


    # 3. Adaptive Thresholding
    # def threshold_adaptive(self):
    #     if self.image is None:
    #         self.label.setText("❌ No image loaded.")
    #         return
    #     gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
    #     result = cv2.adaptiveThreshold(gray, 255,
    #                                 cv2.ADAPTIVE_THRESH_MEAN_C,
    #                                 cv2.THRESH_BINARY,
    #                                 11, 2)
    #     self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))

    def threshold_adaptive(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        height, width = gray.shape

        step = width // 4
        parts = [gray[:, i*step:(i+1)*step] for i in range(4)]

        result_parts = []
        for part in parts:
            thresh_part = cv2.adaptiveThreshold(part, 255,
                                                cv2.ADAPTIVE_THRESH_MEAN_C,
                                                cv2.THRESH_BINARY,
                                                11, 2)
            result_parts.append(thresh_part)

        result = np.concatenate(result_parts, axis=1)

        self.show_images(cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR), cv2.cvtColor(result, cv2.COLOR_GRAY2BGR))


    #sobel detector
    def sobel_detector(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return

        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        sobel_x = np.array([[-1, 0, 1],
                            [-2, 0, 2],
                            [-1, 0, 1]])

        sobel_y = np.array([[-1, -2, -1],
                            [ 0,  0,  0],
                            [ 1,  2,  1]])

        filtered_x = self.apply_filter(gray, sobel_x)
        filtered_y = self.apply_filter(gray, sobel_y)

        sobel_x_img = np.clip(np.abs(filtered_x), 0, 255).astype(np.uint8)
        sobel_y_img = np.clip(np.abs(filtered_y), 0, 255).astype(np.uint8)
        combined_gray = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        combined_x = cv2.cvtColor(sobel_x_img, cv2.COLOR_GRAY2BGR)
        combined_y = cv2.cvtColor(sobel_y_img, cv2.COLOR_GRAY2BGR)

        self.show_multiple_images([combined_gray, combined_x, combined_y], ["Original", "Sobel X", "Sobel Y"])


    # apply filter related with sobel detector
    def apply_filter(self, img, kernel):
        h, w = img.shape
        k = kernel.shape[0]
        pad = k // 2
        padded = np.pad(img, ((pad, pad), (pad, pad)), mode='constant', constant_values=0)
        output = np.zeros_like(img, dtype=np.float64)

        for i in range(h):
            for j in range(w):
                region = padded[i:i+k, j:j+k]
                output[i, j] = np.sum(region * kernel)
        
        return output

     #for showing original, sobel x , sobel y 
    def show_multiple_images(self, images, titles):
        import matplotlib.pyplot as plt

        plt.figure(figsize=(12, 4))
        for i in range(len(images)):
            plt.subplot(1, len(images), i + 1)
            plt.imshow(cv2.cvtColor(images[i], cv2.COLOR_BGR2RGB))
            plt.title(titles[i])
            plt.axis('off')
        plt.tight_layout()
        plt.show()

    
        # Dilation
    def morphology_dilation(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        dilated = self.manual_dilate(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(dilated, cv2.COLOR_GRAY2BGR))


    # Erosion
    def morphology_erosion(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        eroded = self.manual_erode(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(eroded, cv2.COLOR_GRAY2BGR))


    # Opening
    def morphology_opening(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        opened = self.manual_opening(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(opened, cv2.COLOR_GRAY2BGR))


    # Internal Boundary
    def morphology_internal_boundary(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        internal = self.internal_boundary(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(internal, cv2.COLOR_GRAY2BGR))


    # External Boundary
    def morphology_external_boundary(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        external = self.external_boundary(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(external, cv2.COLOR_GRAY2BGR))


    # Morphological Gradient
    def morphology_gradient(self):
        if self.image is None:
            self.label.setText("❌ No image loaded.")
            return
        gray = cv2.cvtColor(self.image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        kernel = np.ones((3, 3), dtype=np.uint8)
        gradient = self.morphological_gradient(binary, kernel)
        self.show_images(cv2.cvtColor(binary, cv2.COLOR_GRAY2BGR), cv2.cvtColor(gradient, cv2.COLOR_GRAY2BGR))

    #functions related with morphology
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

    def internal_boundary(self, gray, kernel):
        return cv2.subtract(gray, self.manual_erode(gray, kernel))

    def external_boundary(self, gray, kernel):
        return cv2.subtract(self.manual_dilate(gray, kernel), gray)

    def morphological_gradient(self, gray, kernel):
        return cv2.subtract(self.manual_dilate(gray, kernel), self.manual_erode(gray, kernel))

    
    def create_restoration_menu(self):
        menu = QMenu("Image Restoration", self)

        sp_menu = QMenu("Salt and Pepper Noise", self)
        sp_menu.addAction("Average Filter", self.average_filter_snp)
        sp_menu.addAction("Median Filter", self.median_filter_snp)
        sp_menu.addAction("Outlier Method", self.outlier_filter_snp)


        gaussian_menu = QMenu("Gaussian Noise", self)
        gaussian_menu.addAction("Image Averaging", self.image_averaging)
        gaussian_menu.addAction("Average Filter", self.average_filter_gaussian)

        menu.addMenu(sp_menu)
        menu.addMenu(gaussian_menu)
        return menu
    
    def create_neighborhood_menu(self):
        menu = QMenu("Neighborhood Processing", self)

        sp_menu = QMenu("Linear Filter", self)
        sp_menu.addAction("Average Filter", self.average_filter)
        sp_menu.addAction("Laplacian Filter", self.Laplacian_Filter)
        

        gaussian_menu = QMenu("Non Filter", self)
        gaussian_menu.addAction("Most Frequent Values(Mode)", self.Mode)
        gaussian_menu.addAction("Maximum", self.Maximum)
        gaussian_menu.addAction("Minimum", self.Minimum)
        gaussian_menu.addAction("Median", self.Median)

        menu.addMenu(sp_menu)
        menu.addMenu(gaussian_menu)
        return menu
    
    def create_segmentation_menu(self):
        menu = QMenu("Image Segmentation", self)

        sp_menu = QMenu("thresholding", self)
        sp_menu.addAction("Basic Global", self.threshold_basic)
        sp_menu.addAction("Automatic", self.threshold_otsu)
        sp_menu.addAction("Adaptive", self.threshold_adaptive)
        
        menu.addMenu(sp_menu)
        return menu
    
    def create_morphology_menu(self):
        menu = QMenu("Mathematical Morphology", self)

        menu.addAction("Image Dilation", self.morphology_dilation)
        menu.addAction("Image Erosion", self.morphology_erosion)
        menu.addAction("Image Opening", self.morphology_opening)

        boundary_menu = QMenu("Boundary Extraction", self)
        boundary_menu.addAction("Morphological Gradient", self.morphology_gradient)
        boundary_menu.addAction("External Boundary", self.morphology_external_boundary)
        boundary_menu.addAction("Internal Boundary", self.morphology_internal_boundary)


        menu.addMenu(boundary_menu)
        return menu

    
   

    def create_color_ops_menu(self):
        color_menu = QMenu("Color Image Operation", self)

        lighting_menu = QMenu("5- Changing the image lighting color", self)
        lighting_menu.addAction("Change Red", self.change_red_lightning)
        lighting_menu.addAction("Change green", self.change_green_lightning)
        lighting_menu.addAction("Change blue", self.change_blue_lightning)

        swap_menu = QMenu("6- Swapping image channels", self)
        swap_menu.addAction("Swap R and G", self.swap_red_green)
        swap_menu.addAction("Swap R and B", self.swap_red_blue)
        swap_menu.addAction("Swap G and B", self.swap_green_blue)
        swap_menu.addAction("Swap All Channels", self.swap_all_channels)

        eliminate_menu = QMenu("7- Eliminating color channels", self)
        eliminate_menu.addAction("Choose Channels to Eliminate", self.eliminate_color_channels)

        color_menu.addMenu(lighting_menu)
        color_menu.addMenu(swap_menu)
        color_menu.addMenu(eliminate_menu)
        return color_menu

    def swap_image_channels(self):
        if self.image is None or self.image.shape[2] != 3:
            self.label.setText("❌ Color image required!")
            return

        dialog = QDialog(self, flags=Qt.Window | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        dialog.setWindowModality(Qt.ApplicationModal)
        dialog.setWindowTitle("Choose Channels to Swap")
        dialog.setFixedSize(250, 180)

        layout = QVBoxLayout()
        r_g_cb = QCheckBox("Swap Red and Green")
        r_b_cb = QCheckBox("Swap Red and Blue")
        g_b_cb = QCheckBox("Swap Green and Blue")
        layout.addWidget(r_g_cb)
        layout.addWidget(r_b_cb)
        layout.addWidget(g_b_cb)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        layout.addWidget(button_box)
        dialog.setLayout(layout)

        def on_accept():
            result = self.image.copy()
            if r_g_cb.isChecked():
                result[:, :, 0], result[:, :, 1] = result[:, :, 1], result[:, :, 0]  # Swap Red and Green
            if r_b_cb.isChecked():
                result[:, :, 0], result[:, :, 2] = result[:, :, 2], result[:, :, 0]  # Swap Red and Blue
            if g_b_cb.isChecked():
                result[:, :, 1], result[:, :, 2] = result[:, :, 2], result[:, :, 1]  # Swap Green and Blue
            self.show_images(self.image, result)
            dialog.accept()

        button_box.accepted.connect(on_accept)
        button_box.rejected.connect(dialog.reject)
        dialog.exec_()

    def swap_all_channels(self):
        if self.image is None or self.image.shape[2] != 3:
            self.label.setText("❌ Color image required!")
            return

        result = self.image.copy()
        # Swap all three channels in a circular manner: Red <-> Green <-> Blue
        result[:, :, 0], result[:, :, 1], result[:, :, 2] = result[:, :, 1], result[:, :, 2], result[:, :, 0]
        self.show_images(self.image, result)

    def eliminate_color_channels(self):
        if self.image is None or self.image.shape[2] != 3:
            self.label.setText("❌ Color image required!")
            return

        dialog = QDialog(self, flags=Qt.Window | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        dialog.setWindowModality(Qt.ApplicationModal)
        dialog.setWindowTitle("Choose Channels to Eliminate")
        dialog.setFixedSize(250, 180)

        layout = QVBoxLayout()
        r_cb, g_cb, b_cb = QCheckBox("Red"), QCheckBox("Green"), QCheckBox("Blue")
        layout.addWidget(r_cb)
        layout.addWidget(g_cb)
        layout.addWidget(b_cb)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        layout.addWidget(button_box)
        dialog.setLayout(layout)

        def on_accept():
            result = self.image.copy()
            if r_cb.isChecked():
                result[:, :, 2] = 0
            if g_cb.isChecked():
                result[:, :, 1] = 0
            if b_cb.isChecked():
                result[:, :, 0] = 0
            self.show_images(self.image, result)
            dialog.accept()

        button_box.accepted.connect(on_accept)
        button_box.rejected.connect(dialog.reject)
        dialog.exec_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ImageProcessorApp()
    window.show()
    sys.exit(app.exec_())
