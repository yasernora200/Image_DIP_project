# Dilation
        #         for group_name, ops in self.operations.items():
        #             group_box = QGroupBox(group_name)
        #             group_layout = QVBoxLayout()

        #             group_button = QPushButton(group_name)

        #             if callable(ops):
        #                 # لما ops function: اربط الزر بتشغيل الدالة عند الضغط
        #                 group_button.clicked.connect(ops)
        #             else:
        #                 # لو ops قائمة من العمليات: اعمل قائمة (dropdown menu)
        #                 menu = QMenu(group_button)
        #                 for op_name, func in ops:
        #                     action = QAction(op_name, self)
        #                     action.triggered.connect(func)
        #                     menu.addAction(action)
        #                 group_button.setMenu(menu)

        #             group_layout.addWidget(group_button)
        #             group_box.setLayout(group_layout)
        #             scroll_layout.addWidget(group_box)

        #         button_panel.addWidget(scroll_area)
        #         main_layout.addLayout(button_panel, 40)

        #         self.right_background = QLabel()
        #         self.right_background.setAlignment(Qt.AlignCenter)
        #         self.right_background.setStyleSheet("""
        #             background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0,
        #                 stop:0 #e3f2fd, stop:1 #bbdefb);
        #             border-radius: 10px;
        #             padding: 5px;
        #         """)
        #         main_layout.addWidget(self.right_background, 60)
