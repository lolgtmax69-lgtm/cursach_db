from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
                             QPushButton, QFontComboBox, QSpinBox, QApplication)
from PyQt6.QtGui import QFont


class SettingsWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Настройки")
        self.resize(400, 300)
        self.setStyleSheet("QWidget { background-color: #f0f0f0; color: black; }")

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Тема оформления:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Светлая", "Тёмная"])

        app = QApplication.instance()
        if "#2b2b2b" in app.styleSheet():
            self.theme_combo.setCurrentText("Тёмная")
        else:
            self.theme_combo.setCurrentText("Светлая")

        self.theme_combo.currentIndexChanged.connect(self.update_styles)
        layout.addWidget(self.theme_combo)
        layout.addSpacing(15)

        layout.addWidget(QLabel("Шрифт интерфейса:"))
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(app.font())
        self.font_combo.currentFontChanged.connect(self.update_styles)
        layout.addWidget(self.font_combo)

        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Размер шрифта:"))
        self.size_spin = QSpinBox()
        self.size_spin.setRange(8, 24)
        self.size_spin.setValue(app.font().pointSize())
        self.size_spin.valueChanged.connect(self.update_styles)
        size_layout.addWidget(self.size_spin)
        layout.addLayout(size_layout)
        layout.addStretch()

        btn_close = QPushButton("Закрыть")
        btn_close.clicked.connect(self.close)
        layout.addWidget(btn_close)
        self.setLayout(layout)

    def update_styles(self):
        app = QApplication.instance()
        theme = self.theme_combo.currentText()
        font_family = self.font_combo.currentFont().family()
        font_size = self.size_spin.value()

        if theme == "Тёмная":
            base_style = """
                QWidget { background-color: #2b2b2b; color: #ffffff; }
                QLineEdit, QTextEdit, QTableWidget, QComboBox, QSpinBox, QFontComboBox { background-color: #3c3c3c; color: white; border: 1px solid #555; }
                QTableWidget::item { background-color: #3c3c3c; color: white; }
                QHeaderView::section { background-color: #444; color: white; border: 1px solid #555; }
                QPushButton { background-color: #555; color: white; border: 1px solid #777; padding: 4px; }
                QPushButton:hover { background-color: #666; }
                QMenuBar { background-color: #2b2b2b; color: white; }
                QMenuBar::item:selected { background-color: #555; }
                QMenu { background-color: #2b2b2b; color: white; border: 1px solid #555; }
                QMenu::item:selected { background-color: #555; }
                QTabWidget::pane { border: 1px solid #555; }
                QTabBar::tab { background: #3c3c3c; color: #aaaaaa; padding: 8px 15px; border: 1px solid #555; border-bottom: none; }
                QTabBar::tab:selected { background: #555; color: white; }
                QTabBar::tab:hover { background: #4a4a4a; }
            """
            self.setStyleSheet(
                "QWidget { background-color: #2b2b2b; color: white; } QComboBox, QSpinBox, QFontComboBox { background-color: #3c3c3c; color: white; } QPushButton { background-color: #555; color: white; }")
        else:
            base_style = ""
            self.setStyleSheet("QWidget { background-color: #f0f0f0; color: black; }")

        font_style = f"""
            QMenuBar, QMenu, QTabBar, QPushButton, QLabel {{ font-family: "{font_family}"; font-size: {font_size}pt; }}
            QTableWidget, QTextEdit, QLineEdit, QComboBox, QSpinBox, QFontComboBox {{ font-family: Arial; font-size: 10pt; }}
        """
        app.setStyleSheet(base_style + font_style)
        app.setFont(QFont(font_family, font_size))