from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLineEdit, QHeaderView, QMessageBox, QFileDialog,
    QDialog, QFormLayout, QLabel, QDialogButtonBox, QTextEdit, QComboBox,
    QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QDate, QPropertyAnimation, QEasingCurve, QRect, QTimer, QPoint
from PyQt6.QtGui import QIcon, QColor, QPainter, QBrush, QPen
import csv
import datetime
import re

from db_manager import execute_select, execute_dml

class RippleButton(QPushButton):
    def __init__(self, text, emoji_icon="", color="#4CAF50", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setText(f"{emoji_icon} {text}" if emoji_icon else text)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.base_color = color

        # Тень для объема
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(10)
        self.shadow.setColor(QColor(0, 0, 0, 100))
        self.shadow.setOffset(0, 3)
        self.setGraphicsEffect(self.shadow)

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border-radius: 8px;
                padding: 8px 20px;
                font-weight: bold;
                font-size: 14px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {self._lighten_color(color)};
            }}
        """)

        self.ripples = []
        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self.start_pulse)
        self.pulse_timer.start(2000)

    def _lighten_color(self, hex_color):
        return hex_color

    def start_pulse(self):
        self.pulse_anim = QPropertyAnimation(self.shadow, b"blurRadius")
        self.pulse_anim.setDuration(1000)
        self.pulse_anim.setStartValue(5)
        self.pulse_anim.setEndValue(20)
        self.pulse_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.pulse_anim.start()

    def mousePressEvent(self, event):
        self.ripples.append((event.position(), 0, 255))
        self.update()
        super().mousePressEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for i, (pos, radius, alpha) in enumerate(self.ripples):
            if alpha > 0:
                painter.setBrush(QBrush(QColor(255, 255, 255, alpha)))
                painter.setPen(Qt.PenStyle.NoPen)
                painter.drawEllipse(pos, radius, radius)
                self.ripples[i] = (pos, radius + 5, alpha - 15)
                self.update()
            else:
                self.ripples.pop(i)
                break
class DataTableWindow(QWidget):
    def __init__(self, title: str, table_name: str, perms: dict):
        super().__init__()
        self.setWindowTitle(title)
        self.resize(950, 650)
        self.table_name = table_name
        self.perms = perms
        self.columns = []
        self.pk_column = None

        layout = QVBoxLayout()
        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Поиск...")
        self.search_input.setStyleSheet("padding: 8px; border: 2px solid #ddd; border-radius: 8px; font-size: 14px;")
        self.search_input.textChanged.connect(self.filter_table)
        toolbar.addWidget(self.search_input)

        if self.perms.get("w"):
            btn_add = RippleButton("Добавить", "➕", "#4CAF50")
            btn_add.clicked.connect(self.add_record)
            toolbar.addWidget(btn_add)

        if self.perms.get("e"):
            btn_edit = RippleButton("Изменить", "✏️", "#2196F3")
            btn_edit.clicked.connect(self.edit_record)
            toolbar.addWidget(btn_edit)

        if self.perms.get("d"):
            btn_del = RippleButton("Удалить", "❌", "#f44336")
            btn_del.clicked.connect(self.delete_record)
            toolbar.addWidget(btn_del)

        btn_refresh = RippleButton("Обновить", "🔄", "#FF9800")
        btn_refresh.clicked.connect(self.load_data)
        toolbar.addWidget(btn_refresh)

        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget { 
                border: 2px solid #ddd; 
                gridline-color: #eee; 
                font-size: 13px;
                selection-background-color: #b3d9ff;
                background-color: white;
            }
            QHeaderView::section { 
                background-color: #2c3e50; 
                color: white;
                padding: 6px; 
                border: 1px solid #34495e; 
                font-weight: bold; 
                font-size: 13px;
            }
        """)
        layout.addWidget(self.table)

        self.setLayout(layout)
        self.load_data()

    def load_data(self):
        joins = {
            "Сотрудник": {"id_Город": ("Город", "Название_города"), "id_Улица": ("Улица", "Название_улицы"),
                          "id_Бригада": ("Бригада", "Название_бригады")},
            "Изделие": {"id_Категория_изделий": ("Категория_изделий", "Название_категории")},
            "Оборудование": {"id_Лаборатория": ("Лаборатория", "Название_лаборатории")},
            "Запись_в_трудовой_книге": {"id_Должность": ("Должность", "Название_должности"),
                                        "id_Сотрудник": ("Сотрудник", "Фамилия")}
        }

        base_table = self.table_name
        select_fields = "*"
        join_clause = ""

        if base_table in joins:
            select_parts = [f'{base_table}.*']
            for i, (fk_field, (join_table, name_field)) in enumerate(joins[base_table].items()):
                alias = f"t{i}"
                join_clause += f' LEFT JOIN "{join_table}" {alias} ON "{base_table}"."{fk_field}" = {alias}."{fk_field}"'
                select_parts.append(f'{alias}."{name_field}" as "{fk_field}_name"')
            select_fields = ", ".join(select_parts)

        sql = f'SELECT {select_fields} FROM "{base_table}"{join_clause}'

        try:
            data = execute_select(sql)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить таблицу:\n{e}")
            return

        if not data:
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            return

        self.columns = list(data[0].keys())
        self.pk_column = self.columns[0]

        self.table.setColumnCount(len(self.columns))
        self.table.setHorizontalHeaderLabels(self.columns)
        self.table.setRowCount(len(data))

        for r, row in enumerate(data):
            for c, col in enumerate(self.columns):
                val = "" if row[col] is None else str(row[col])
                self.table.setItem(r, c, QTableWidgetItem(val))

        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

    def filter_table(self, text: str):
        text = text.lower()
        for row in range(self.table.rowCount()):
            match = any(
                text in (self.table.item(row, col).text().lower() if self.table.item(row, col) else "") for col in
                range(self.table.columnCount()))
            self.table.setRowHidden(row, not match)

    def _selected_row_values(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите строку.")
            return None, None
        pk_value = self.table.item(row, 0).text()
        values = {self.columns[i]: self.table.item(row, i).text() for i in range(len(self.columns))}
        return pk_value, values

    def add_record(self):
        cols_for_add = [c for c in self.columns if c != self.pk_column and not c.endswith("_name")]
        dlg = RecordDialog(self.table_name, cols_for_add, mode="add", is_new=True, parent=self)

        if dlg.exec():
            data = dlg.get_values()
            placeholders = ", ".join(["%s"] * len(data))
            cols = ", ".join([f'"{c}"' for c in data.keys()])
            sql = f'INSERT INTO "{self.table_name}" ({cols}) VALUES ({placeholders})'
            try:
                if execute_dml(sql, tuple(data.values())):
                    QMessageBox.information(self, "OK", "Запись добавлена.")
                    self.load_data()
                else:
                    QMessageBox.critical(self, "Ошибка БД", "Не удалось добавить запись.")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка ввода", f"Некорректные данные:\n{e}")

    def edit_record(self):
        pk, values = self._selected_row_values()
        if values is None: return
        editable_cols = [c for c in self.columns if c != self.pk_column and not c.endswith("_name")]
        dlg = RecordDialog(self.table_name, editable_cols, mode="edit", initial=values, is_new=False, parent=self)

        if dlg.exec():
            new_data = dlg.get_values()
            set_part = ", ".join([f'"{c}" = %s' for c in new_data.keys()])
            sql = f'UPDATE "{self.table_name}" SET {set_part} WHERE "{self.pk_column}" = %s'
            params = tuple(new_data.values()) + (pk,)
            try:
                if execute_dml(sql, params):
                    QMessageBox.information(self, "OK", "Запись изменена.")
                    self.load_data()
                else:
                    QMessageBox.critical(self, "Ошибка БД", "Не удалось изменить запись.")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка ввода", f"Некорректные данные:\n{e}")

    def delete_record(self):
        pk, _ = self._selected_row_values()
        if pk is None: return
        if QMessageBox.question(self, "Подтверждение",
                                f"Удалить запись с {self.pk_column} = {pk}?") != QMessageBox.StandardButton.Yes:
            return
        sql = f'DELETE FROM "{self.table_name}" WHERE "{self.pk_column}" = %s'
        if execute_dml(sql, (pk,)):
            QMessageBox.information(self, "OK", "Запись удалена.")
            self.load_data()
        else:
            QMessageBox.critical(self, "Ошибка", "Не удалось удалить (возможно, есть связи).")

class RecordDialog(QDialog):
    def __init__(self, table_name, columns, mode="add", initial=None, is_new=False, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"{'Добавление' if mode == 'add' else 'Изменение'} — {table_name}")
        self.resize(450, 60 * len(columns) + 80)
        self.columns = columns
        self.inputs = {}
        self.is_new = is_new

        fk_lookups = {
            "id_Город": ("Город", "Название_города"), "id_Улица": ("Улица", "Название_улицы"),
            "id_Бригада": ("Бригада", "Название_бригады"),
            "id_Категория_изделий": ("Категория_изделий", "Название_категории"),
            "id_Лаборатория": ("Лаборатория", "Название_лаборатории"),
            "id_Должность": ("Должность", "Название_должности"),
            "id_Цех": ("Цех", "Название_цеха"), "id_Участок": ("Участок", "Номер_участка"),
            "id_Сотрудник": ("Сотрудник", "Фамилия"), "id_Изделие": ("Изделие", "Название_изделия"),
            "id_Операция": ("Операция", "Название_операции"), "id_Сырьё": ("Сырьё", "Название_сырья"),
            "id_Оборудование": ("Оборудование", "Название_оборудования"),
            "id_Профессия": ("Профессия", "Название_профессии"),
            "id_Квалификация": ("Квалификация", "Уровень_квалификации"),
            "id_Специальность": ("Специальность", "Название_специальности"),
            "id_Место_работы": ("Место_работы", "Название_места_работы"),
            "id_СП": ("Структурное_подразделение", "Название_структурного_подразделения")
        }

        form = QFormLayout()
        for col in columns:
            if col in fk_lookups:
                combo = QComboBox()
                combo.setStyleSheet("padding: 8px; border: 2px solid #ddd; border-radius: 5px;")
                combo.addItem("--- Не выбрано ---", None)
                lookup_table, lookup_name = fk_lookups[col]
                try:
                    items = execute_select(f'SELECT "{col}", "{lookup_name}" FROM "{lookup_table}"')
                    for item in items:
                        combo.addItem(str(item[lookup_name]), item[col])
                except:
                    pass
                if initial and initial.get(col) is not None:
                    idx = combo.findData(int(initial[col]))
                    if idx >= 0: combo.setCurrentIndex(idx)
                self.inputs[col] = combo
                form.addRow(QLabel(col + ":"), combo)
                continue

            le = QLineEdit()
            le.setStyleSheet("padding: 8px; border: 2px solid #ddd; border-radius: 5px; font-size: 14px;")
            if self.is_new:
                if "дата" in col.lower():
                    le.setText(QDate.currentDate().toString("yyyy-MM-dd"))
                elif "стоимость" in col.lower() or "количество" in col.lower() or "зарплата" in col.lower() or "часов" in col.lower():
                    le.setText("0")
                elif "статус" in col.lower():
                    le.setText("В производстве")
                elif "пол" in col.lower():
                    le.setText("М")
            elif initial and initial.get(col) is not None:
                le.setText(str(initial[col]))

            self.inputs[col] = le
            form.addRow(QLabel(col + ":"), le)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.validate_and_accept)
        buttons.rejected.connect(self.reject)

        ok_btn = buttons.button(QDialogButtonBox.StandardButton.Ok)
        ok_btn.setText("💾 Сохранить")
        ok_btn.setStyleSheet(
            "background-color: #4CAF50; color: white; padding: 8px 16px; border-radius: 5px; font-weight: bold;")

        cancel_btn = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_btn.setText("❌ Отмена")
        cancel_btn.setStyleSheet(
            "background-color: #f44336; color: white; padding: 8px 16px; border-radius: 5px; font-weight: bold;")

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def validate_and_accept(self):
        max_lengths = {"Название_изделия": 50, "Фамилия": 25, "Имя": 25, "Отчество": 25, "Название_города": 50,
                       "Название_улицы": 50, "Название_бригады": 50, "Название_цеха": 50, "Номер_участка": 50,
                       "Название_должности": 50, "Название_лаборатории": 50, "Название_оборудования": 25,
                       "Название_операции": 50, "Название_сырья": 25, "Название_профессии": 50,
                       "Уровень_квалификации": 25, "Название_специальности": 25, "Название_места_работы": 50,
                       "Название_структурного_подразделения": 50}
        for col, widget in self.inputs.items():
            if isinstance(widget, QComboBox): continue
            val = widget.text().strip()
            if not val: continue
            if col in max_lengths and len(val) > max_lengths[col]:
                QMessageBox.warning(self, "Ошибка ввода",
                                    f"Поле «{col}» превышает максимальную длину ({max_lengths[col]} символов).\nВы ввели {len(val)} символов.")
                return
            col_lower = col.lower()
            if any(word in col_lower for word in
                   ["id_", "стоимость", "количество", "часов", "вместимость", "производительность", "зарплата", "стаж",
                    "номер"]):
                try:
                    float(val)
                except ValueError:
                    QMessageBox.warning(self, "Ошибка ввода", f"Поле «{col}» должно содержать только числа!")
                    return
            if "дата" in col_lower:
                try:
                    datetime.datetime.strptime(val, '%Y-%m-%d')
                except ValueError:
                    QMessageBox.warning(self, "Ошибка ввода", f"Поле «{col}» должно быть в формате ГГГГ-ММ-ДД.")
                    return
        self.accept()

    def get_values(self):
        result = {}
        for col, widget in self.inputs.items():
            if isinstance(widget, QComboBox):
                result[col] = widget.currentData()
            else:
                result[col] = widget.text() if widget.text() != "" else None
        return result

class DocumentWidget(QWidget):
    def __init__(self, title: str, default_sql: str = ""):
        super().__init__()
        self.setWindowTitle(title)
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Текст SQL-запроса:"))
        self.sql_edit = QTextEdit()
        self.sql_edit.setPlainText(default_sql)
        self.sql_edit.setMaximumHeight(100)
        self.sql_edit.setStyleSheet(
            "font-family: Consolas, monospace; padding: 8px; border: 2px solid #ddd; border-radius: 5px; font-size: 14px;")
        layout.addWidget(self.sql_edit)

        btn_layout = QHBoxLayout()

        self.btn_run = RippleButton("Выполнить", "▶️", "#2196F3")
        self.btn_run.clicked.connect(self.run_query)
        btn_layout.addWidget(self.btn_run)

        self.btn_export = RippleButton("CSV", "📄", "#4CAF50")
        self.btn_export.clicked.connect(self.export_csv)
        btn_layout.addWidget(self.btn_export)

        self.btn_export_excel = RippleButton("Excel", "📊", "#4CAF50")
        self.btn_export_excel.clicked.connect(self.export_excel)
        btn_layout.addWidget(self.btn_export_excel)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.table = QTableWidget()
        self.table.setSortingEnabled(True)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet(
            "QTableWidget { border: 2px solid #ddd; gridline-color: #eee; font-size: 13px; } QHeaderView::section { background-color: #f5f5f5; padding: 6px; border: 1px solid #ddd; font-weight: bold; }")
        layout.addWidget(self.table)

        self.setLayout(layout)
        if default_sql: self.run_query()

    def run_query(self):
        sql = self.sql_edit.toPlainText().strip()
        if not sql: return
        forbidden_keywords = ["drop", "delete", "insert", "update", "alter", "truncate", "create"]
        sql_lower = sql.lower()
        for word in forbidden_keywords:
            if re.search(r'\b' + word + r'\b', sql_lower):
                QMessageBox.warning(self, "Ошибка безопасности",
                                    f"Запрос содержит запрещенное слово: '{word}'.\nРазрешено выполнять только SELECT-запросы.")
                return
        try:
            data = execute_select(sql)
            if not data:
                self.table.setRowCount(0)
                self.table.setColumnCount(0)
                return
            cols = list(data[0].keys())
            self.table.setColumnCount(len(cols))
            self.table.setHorizontalHeaderLabels(cols)
            self.table.setRowCount(len(data))
            for r, row in enumerate(data):
                for c, col in enumerate(cols):
                    self.table.setItem(r, c, QTableWidgetItem("" if row[col] is None else str(row[col])))
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка SQL", str(e))

    def export_csv(self):
        if self.table.rowCount() == 0: return
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить CSV", "report.csv", "CSV (*.csv)")
        if not path: return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            headers = [self.table.horizontalHeaderItem(i).text() for i in range(self.table.columnCount())]
            w.writerow(headers)
            for r in range(self.table.rowCount()):
                w.writerow([self.table.item(r, c).text() for c in range(self.table.columnCount())])

    def export_excel(self):
        try:
            import openpyxl
        except ImportError:
            QMessageBox.warning(self, "Ошибка", "pip install openpyxl")
            return
        if self.table.rowCount() == 0: return
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить Excel", "report.xlsx", "Excel (*.xlsx)")
        if not path: return
        wb = openpyxl.Workbook()
        ws = wb.active
        for c in range(self.table.columnCount()):
            ws.cell(row=1, column=c + 1, value=self.table.horizontalHeaderItem(c).text())
        for r in range(self.table.rowCount()):
            for c in range(self.table.columnCount()):
                ws.cell(row=r + 2, column=c + 1, value=self.table.item(r, c).text())
        wb.save(path)
        QMessageBox.information(self, "OK", f"Сохранено в {path}")