from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QLabel, QFrame, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from db_manager import authenticate_user


class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Вход в систему АИС «Завод транспортных машин»")
        self.setFixedSize(480, 280)

        self.setFont(QFont("Arial", 10))
        self.setStyleSheet("""
            QDialog { background-color: #B0C4DE; }
            QLabel { color: black; background-color: transparent; border: none; font-family: Arial; font-size: 12px; }
            QLineEdit { background-color: white; color: black; border: 1px solid gray; padding: 2px; font-family: Arial; font-size: 12px; }
            QPushButton { background-color: #F0F0F0; color: black; border: 1px solid gray; padding: 5px 20px; font-family: Arial; font-size: 12px; }
            QPushButton:hover { background-color: #E0E0E0; }
            QFrame { background-color: #E6E6FA; border: 2px solid #808080; border-radius: 5px; }
        """)

        self.user_data = None
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_frame = QFrame()
        form_frame.setFixedSize(430, 230)
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(15, 15, 15, 15)

        header_layout = QHBoxLayout()
        icon_label = QLabel("🏭")
        icon_label.setStyleSheet("font-size: 30px; font-family: Arial;")
        header_layout.addWidget(icon_label)

        title_layout = QVBoxLayout()
        title_label = QLabel("АИС «Завод транспортных машин»")
        title_label.setStyleSheet("font-weight: bold; font-size: 13px; font-family: Arial;")
        title_layout.addWidget(title_label)

        version_label = QLabel("Версия 1.0.0.0")
        version_label.setStyleSheet("background-color: #FFD700; font-size: 11px; padding: 2px; font-family: Arial;")
        title_layout.addWidget(version_label)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        form_layout.addLayout(header_layout)
        form_layout.addSpacing(15)

        info_label = QLabel("Введите имя пользователя и пароль")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(info_label)
        form_layout.addSpacing(10)

        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Имя пользователя:"))
        self.login_edit = QLineEdit()
        input_layout.addWidget(self.login_edit)
        form_layout.addLayout(input_layout)

        input_layout2 = QHBoxLayout()
        input_layout2.addWidget(QLabel("Пароль:"))
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_edit.returnPressed.connect(self.do_login)
        input_layout2.addWidget(self.pass_edit)
        form_layout.addLayout(input_layout2)
        form_layout.addSpacing(20)

        btn_layout = QHBoxLayout()
        btn_login = QPushButton("Вход")
        btn_login.clicked.connect(self.do_login)
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_login)
        btn_layout.addWidget(btn_cancel)
        form_layout.addLayout(btn_layout)

        main_layout.addWidget(form_frame)
        self.setLayout(main_layout)

    def do_login(self):
        login = self.login_edit.text().strip()
        pwd = self.pass_edit.text()
        if not login or not pwd:
            QMessageBox.warning(self, "Ошибка", "Заполните оба поля.")
            return
        user = authenticate_user(login, pwd)
        if user:
            self.user_data = user
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль.")