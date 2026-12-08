from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QMessageBox, QLineEdit,
    QLabel, QTabWidget, QMenuBar, QApplication
)
from PyQt6.QtGui import QAction, QIcon
from PyQt6.QtCore import Qt

from db_manager import get_user_menu, change_password
from forms import DataTableWindow, DocumentWidget
from analytics import AnalyticsWidget
from settings import SettingsWidget


class MainWidget(QWidget):
    def __init__(self, user, app_controller):
        super().__init__()
        self.user = user
        self.app_controller = app_controller

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.menubar = QMenuBar()
        self.build_menu()
        self.add_system_menus()
        layout.addWidget(self.menubar)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)

        welcome = QLabel(f"Добро пожаловать, {user['login']}!\nВыберите пункт меню сверху.")
        welcome.setStyleSheet("font-size: 18px; color: #888; margin-top: 50px;")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.tabs.addTab(welcome, "Главная")
        self.tabs.tabBar().setTabButton(0, self.tabs.tabBar().ButtonPosition.RightSide, None)

        layout.addWidget(self.tabs)
        self.setLayout(layout)

    def build_menu(self):
        items = get_user_menu(self.user["id"])
        menu_map = {}
        items.sort(key=lambda x: (x["order_num"] is None, x["order_num"] or 0))
        spravochniki_menu = None

        for it in items:
            pid = it["parent_id"] or 0
            if pid == 0:
                # Если это корень, создаем меню
                menu_obj = self.menubar.addMenu(it["name"])
                menu_map[it["id"]] = menu_obj
                if it["name"] == "Справочники":
                    spravochniki_menu = menu_obj
            else:
                parent = menu_map.get(pid)
                if parent:
                    if not it["func"]:
                        menu_map[it["id"]] = parent.addMenu(it["name"])
                    else:
                        action = QAction(it["name"], self)
                        if it["func"].startswith("CHART:"):
                            action.setIcon(QIcon.fromTheme("office-chart-bar"))
                        elif it["func"].startswith("SELECT") or it["func"].startswith("v_"):
                            action.setIcon(QIcon.fromTheme("x-office-document"))
                        else:
                            action.setIcon(QIcon.fromTheme("x-office-address-book"))

                        action.triggered.connect(lambda _, item=it: self.open_module(item))
                        parent.addAction(action)

        if spravochniki_menu:
            hardcoded_tables = [
                {"id": 50, "name": "Изделия на участках", "func": "Изделие_Участок", "r": True, "w": True, "e": True,
                 "d": True},
                {"id": 51, "name": "Изделия в цехах", "func": "Цех_Изделие", "r": True, "w": True, "e": True,
                 "d": True},
                {"id": 52, "name": "Сырьё для операций", "func": "Сырьё_Операция", "r": True, "w": True, "e": True,
                 "d": True},
                {"id": 53, "name": "Оборудование для операций", "func": "Оборудование_Операция", "r": True, "w": True,
                 "e": True, "d": True},
            ]

            for tbl in hardcoded_tables:
                # Проверяем, нет ли уже такого пункта в меню (чтобы не дублировать)
                existing_actions = [a.text() for a in spravochniki_menu.actions()]
                if tbl["name"] not in existing_actions:
                    action = QAction(tbl["name"], self)
                    action.setIcon(QIcon.fromTheme("x-office-address-book"))
                    action.triggered.connect(lambda _, item=tbl: self.open_module(item))
                    spravochniki_menu.addAction(action)

    def add_system_menus(self):
        help_menu = self.menubar.addMenu("Справка")

        a_manual = QAction(QIcon.fromTheme("help-contents"), "Руководство пользователя", self)
        a_manual.triggered.connect(lambda: self.app_controller.show_help())
        help_menu.addAction(a_manual)

        a_about = QAction(QIcon.fromTheme("help-about"), "О программе", self)
        a_about.triggered.connect(lambda: self.app_controller.show_about())
        help_menu.addAction(a_about)

        misc_menu = self.menubar.addMenu("Разное")

        a_settings = QAction(QIcon.fromTheme("preferences-system"), "Настройка", self)
        a_settings.triggered.connect(self.open_settings)
        misc_menu.addAction(a_settings)

        a3 = QAction(QIcon.fromTheme("system-lock-screen"), "Сменить пароль", self)
        a3.triggered.connect(lambda: self.app_controller.show_change_password())
        misc_menu.addAction(a3)

        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.app_controller.logout)
        self.menubar.addAction(exit_action)

    def open_settings(self):
        self.settings_window = SettingsWidget()
        self.settings_window.show()

    def open_module(self, item: dict):
        name, func = item["name"], item["func"]
        perms = {"r": item.get("r", True), "w": item.get("w", True), "e": item.get("e", True), "d": item.get("d", True)}

        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == name:
                self.tabs.setCurrentIndex(i)
                return

        try:
            if func and func.startswith("CHART:"):
                is_dark = "#2b2b2b" in QApplication.instance().styleSheet()
                widget = AnalyticsWidget(chart_type=func, title=name, is_dark=is_dark)

            elif func and (func.lower().startswith("select") or func.startswith("v_") or func.startswith("mv_")):
                default_sql = func if func.lower().startswith("select") else f'SELECT * FROM "{func}"'
                widget = DocumentWidget(name, default_sql)

            else:
                widget = DataTableWindow(name, func, perms)

            self.tabs.addTab(widget, name)
            self.tabs.setCurrentWidget(widget)

        except Exception as e:
            QMessageBox.critical(self, "Ошибка",
                                 f"Не удалось открыть форму '{name}':\n{e}\n\nПроверьте, есть ли таблица '{func}' в базе данных.")

    def close_tab(self, index):
        if index != 0:
            self.tabs.removeTab(index)