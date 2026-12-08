from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                             QPushButton, QTextEdit, QMessageBox, QFormLayout, QScrollArea)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QIcon, QImage, QTextDocument
from db_manager import change_password
import os

class ChangePasswordWidget(QWidget):
    def __init__(self, user, app_controller):
        super().__init__()
        self.user = user
        self.app_controller = app_controller
        self.setStyleSheet("background-color: #f0f0f0; color: black;")
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 50, 50, 50)

        panel = QWidget()
        panel.setStyleSheet("background-color: white; border-radius: 8px; border: 1px solid #ccc;")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("🔑 Смена пароля")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: black; border: none;")
        panel_layout.addWidget(title)
        panel_layout.addSpacing(15)

        form = QFormLayout()
        self.old_pass = QLineEdit()
        self.old_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.old_pass.setStyleSheet(
            "padding: 5px; border: 1px solid #aaa; border-radius: 3px; color: black; background-color: white;")

        self.new_pass = QLineEdit()
        self.new_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pass.setStyleSheet(
            "padding: 5px; border: 1px solid #aaa; border-radius: 3px; color: black; background-color: white;")

        self.confirm_pass = QLineEdit()
        self.confirm_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pass.setStyleSheet(
            "padding: 5px; border: 1px solid #aaa; border-radius: 3px; color: black; background-color: white;")

        lbl_old = QLabel("Прежний пароль:")
        lbl_old.setStyleSheet("color: black; border: none;")
        lbl_new = QLabel("Новый пароль:")
        lbl_new.setStyleSheet("color: black; border: none;")
        lbl_conf = QLabel("Подтвердите:")
        lbl_conf.setStyleSheet("color: black; border: none;")

        form.addRow(lbl_old, self.old_pass)
        form.addRow(lbl_new, self.new_pass)
        form.addRow(lbl_conf, self.confirm_pass)
        panel_layout.addLayout(form)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: red; font-weight: bold; border: none;")
        panel_layout.addWidget(self.status_lbl)
        panel_layout.addSpacing(15)

        btn_layout = QHBoxLayout()

        btn_save = QPushButton(QIcon.fromTheme("document-save"), " Сохранить")
        btn_save.setStyleSheet(
            "background-color: #4CAF50; color: white; padding: 8px 15px; border-radius: 4px; border: none; font-weight: bold;")
        btn_save.clicked.connect(self.save_pass)

        btn_back = QPushButton(QIcon.fromTheme("go-previous"), " Отмена")
        btn_back.setStyleSheet(
            "background-color: #f44336; color: white; padding: 8px 15px; border-radius: 4px; border: none; font-weight: bold;")
        btn_back.clicked.connect(self.app_controller.back_to_main)

        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_back)
        panel_layout.addLayout(btn_layout)
        main_layout.addWidget(panel)
        self.setLayout(main_layout)

    def save_pass(self):
        old_p = self.old_pass.text()
        new_p = self.new_pass.text()
        conf_p = self.confirm_pass.text()

        if not old_p or not new_p or not conf_p:
            self.status_lbl.setText("Заполните все поля!")
            return
        if new_p != conf_p:
            self.status_lbl.setText("Новые пароли не совпадают!")
            return

        if change_password(self.user["id"], new_p):
            self.status_lbl.setStyleSheet("color: green; font-weight: bold; border: none;")
            self.status_lbl.setText("Пароль успешно изменен!")
            self.old_pass.clear();
            self.new_pass.clear();
            self.confirm_pass.clear()
        else:
            self.status_lbl.setStyleSheet("color: red; font-weight: bold; border: none;")
            self.status_lbl.setText("Ошибка при смене пароля.")

class HelpWidget(QWidget):
    def __init__(self, app_controller):
        super().__init__()
        self.app_controller = app_controller

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Руководство пользователя")
        title.setStyleSheet("font-size: 22px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: white; }")

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        text_browser = QTextEdit()
        text_browser.setReadOnly(True)
        text_browser.setStyleSheet(
            "QTextEdit { background-color: white; color: black; border: 1px solid #ccc; padding: 15px; font-size: 14px; }")

        # Путь к картинкам
        current_dir = os.path.dirname(os.path.abspath(__file__))
        img_dir = os.path.join(current_dir, "images")
        if not os.path.exists(img_dir):
            img_dir = os.path.join(os.getcwd(), "images")

        steps = [
            ("1. Запуск системы и авторизация",
             "Для начала работы запустите исполняемый файл приложения. Введите логин и пароль, выданные администратором.",
             "1.png", "Рисунок 1 – Окно авторизации"),
            ("2. Главное окно и навигация",
             "После успешной аутентификации открывается главное окно. Верхняя панель содержит меню, которое строится динамически.",
             "2.png", "Рисунок 2 – Главное окно системы"),
            ("3. Работа со справочниками",
             "Для просмотра данных выберите нужный пункт в меню «Справочники». Доступен поиск и сортировка.", "3.png",
             "Рисунок 3 – Просмотр справочника"),
            ("4. Добавление новой записи",
             "Нажмите кнопку «Добавить». Система автоматически заполнит некоторые поля значениями по умолчанию.",
             "4.png", "Рисунок 4 – Диалоговое окно добавления"),
            ("5. Использование выпадающих списков",
             "Поля, ссылающиеся на другие таблицы, превращаются в выпадающие списки для удобства выбора.", "5.png",
             "Рисунок 5 – Выбор из выпадающего списка"),
            ("6. Проверка корректности данных",
             "Система блокирует сохранение при вводе неверных данных (букв в числовое поле или неверного формата даты).",
             "6.png", "Рисунок 6 – Предупреждение о неверном вводе"),
            ("7. Удаление записей", "При удалении записи система запрашивает подтверждение действия.", "7.png",
             "Рисунок 7 – Подтверждение удаления"),
            ("8. Работа с промежуточными таблицами",
             "В меню «Справочники» также доступны таблицы связей (например, «Изделия в цехах»).", "8.png",
             "Рисунок 8 – Работа с таблицей связей"),
            ("9. Формирование отчетов (Документы)",
             "В разделе «Документы» можно выполнить SQL-запрос и выгрузить результат в CSV или Excel.", "9.png",
             "Рисунок 9 – Выполнение запроса"),
            ("10. Защита от SQL-инъекций",
             "Если попытаться ввести запрещенные команды (например, DELETE), система выдаст ошибку безопасности.",
             "10.png", "Рисунок 10 – Блокировка опасного запроса"),
            ("11. Просмотр аналитики",
             "Раздел «Аналитика» содержит интерактивные графики. Их можно экспортировать в PNG.", "11.png",
             "Рисунок 11 – Аналитический график"),
            ("12. Настройка интерфейса", "В меню «Разное -> Настройка» можно сменить тему и шрифт.", "12.png",
             "Рисунок 12 – Окно настроек"),
            ("13. Завершение работы", "Кнопка «Выход» завершает сессию и возвращает к окну авторизации.", "13.png",
             "Рисунок 13 – Выход из системы")
        ]

        cursor = text_browser.textCursor()

        for title_text, desc_text, img_name, caption in steps:
            # Загружаем картинку в память
            img_path = os.path.join(img_dir, img_name)
            image = QImage(img_path)
            img_tag = ""

            if not image.isNull():
                if image.width() > 800:
                    image = image.scaledToWidth(800, Qt.TransformationMode.SmoothTransformation)
                text_browser.document().addResource(QTextDocument.ResourceType.ImageResource, QUrl(img_name), image)
                img_tag = f'<img src="{img_name}" style="margin-top: 10px; margin-bottom: 5px;">'
            else:
                img_tag = f'<br><span style="color:red;">[Картинка {img_name} не найдена]</span><br>'

            # Верстаем блок через HTML-таблицу для идеальных отступов
            html_block = f"""
            <table width="100%" cellspacing="0" cellpadding="0" style="margin-bottom: 30px;">
                <tr>
                    <td>
                        <h3 style="color: #2c3e50; margin-top: 0px; margin-bottom: 5px;">{title_text}</h3>
                        <p style="margin-top: 0px; margin-bottom: 10px;">{desc_text}</p>
                        <div style="text-align: center;">
                            {img_tag}
                        </div>
                        <div style="text-align: center; font-style: italic; color: #555; font-size: 12px; margin-top: 5px;">
                            {caption}
                        </div>
                    </td>
                </tr>
            </table>
            """

            cursor.insertHtml(html_block)

        content_layout.addWidget(text_browser)
        scroll.setWidget(content)
        layout.addWidget(scroll)

        btn_back = QPushButton(QIcon.fromTheme("go-previous"), " Вернуться назад")
        btn_back.setStyleSheet(
            "background-color: #2196F3; color: white; padding: 10px; border-radius: 4px; font-weight: bold; border: none;")
        btn_back.clicked.connect(self.app_controller.back_to_main)
        layout.addWidget(btn_back)

        self.setLayout(layout)

class AboutWidget(QWidget):
    def __init__(self, app_controller):
        super().__init__()
        self.app_controller = app_controller
        self.setStyleSheet("background-color: #2c3e50;")
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        icon = QLabel("🏭")
        icon.setStyleSheet("font-size: 80px; color: white;")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        title = QLabel("АИС «Завод транспортных машин»")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: white; margin-bottom: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        desc = QLabel(
            "<p style='font-size: 16px; line-height: 160%; text-align: center;'>"
            "<b>Тема курсовой работы:</b><br>"
            "Разработка фрагмента информационной системы<br><br>"
            "<b>Год:</b> 2026<br>"
            "<b>Разработал:</b> Василенко Н.Е.<br>"
            "<b>Группа:</b> АВТ-412<br><br>"
            "Технологии: Python (PyQt6), PostgreSQL, Matplotlib"
            "</p>"
        )
        desc.setStyleSheet("font-size: 16px; color: #ecf0f1;")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)
        layout.addSpacing(30)

        btn_back = QPushButton(QIcon.fromTheme("go-previous"), " Вернуться назад")
        btn_back.setStyleSheet(
            "background-color: #3498db; color: white; padding: 10px 20px; border-radius: 4px; font-weight: bold; border: none;")
        btn_back.clicked.connect(self.app_controller.back_to_main)
        layout.addWidget(btn_back, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(layout)