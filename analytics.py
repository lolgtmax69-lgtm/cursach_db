from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog, QMessageBox, QLabel)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from db_manager import execute_select


class AnalyticsWidget(QWidget):
    def __init__(self, chart_type, title, is_dark=False):
        super().__init__()
        self.setWindowTitle(title)
        self.chart_type = chart_type
        self.is_dark = is_dark

        layout = QVBoxLayout()
        top_panel = QHBoxLayout()
        top_panel.addWidget(QLabel(f"График: {title}"))

        btn_refresh = QPushButton("Обновить данные")
        btn_refresh.clicked.connect(self.update_chart)
        top_panel.addWidget(btn_refresh)

        btn_export = QPushButton("Экспорт графика (PNG)")
        btn_export.clicked.connect(self.export_chart)
        top_panel.addWidget(btn_export)

        layout.addLayout(top_panel)

        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        self.setLayout(layout)
        self.update_chart()

    def _apply_theme(self, ax):
        if self.is_dark:
            self.figure.patch.set_facecolor('#2b2b2b')
            ax.set_facecolor('#2b2b2b')
            ax.tick_params(colors='white')
            ax.xaxis.label.set_color('white')
            ax.yaxis.label.set_color('white')
            ax.title.set_color('white')
        else:
            self.figure.patch.set_facecolor('white')
            ax.set_facecolor('white')

    def update_chart(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        self._apply_theme(ax)

        try:
            if self.chart_type == "CHART:category_products":
                sql = 'SELECT к."Название_категории", COUNT(и."id_Изделие") as count FROM "Категория_изделий" к LEFT JOIN "Изделие" и ON к."id_Категория_изделий" = и."id_Категория_изделий" GROUP BY к."Название_категории" HAVING COUNT(и."id_Изделие") > 0'
                data = execute_select(sql)
                if data:
                    labels = [row["Название_категории"] for row in data]
                    sizes = [row["count"] for row in data]
                    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
                    ax.set_title("Распределение изделий по категориям")
                    ax.axis('equal')
                    if self.is_dark:
                        for text in texts: text.set_color('white')
                        for autotext in autotexts: autotext.set_color('white')

            elif self.chart_type == "CHART:lab_equipment":
                sql = 'SELECT л."Название_лаборатории", COUNT(о."id_Оборудование") as count FROM "Лаборатория" л LEFT JOIN "Оборудование" о ON л."id_Лаборатория" = о."id_Лаборатория" GROUP BY л."Название_лаборатории"'
                data = execute_select(sql)
                if data:
                    names = [row["Название_лаборатории"] for row in data]
                    counts = [row["count"] for row in data]
                    ax.bar(names, counts, color='lightgreen')
                    ax.set_ylabel('Количество оборудования')
                    ax.set_title('Оборудование по лабораториям')
                    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

            elif self.chart_type == "CHART:gender_staff":
                sql = 'SELECT "Пол", COUNT(*) as count FROM "Сотрудник" GROUP BY "Пол"'
                data = execute_select(sql)
                if data:
                    labels = ["Мужчины" if row["Пол"] == 'М' else "Женщины" for row in data]
                    sizes = [row["count"] for row in data]
                    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90,
                                                      colors=['#66b3ff', '#ff9999'])
                    ax.set_title("Распределение сотрудников по полу")
                    ax.axis('equal')
                    if self.is_dark:
                        for text in texts: text.set_color('white')
                        for autotext in autotexts: autotext.set_color('white')

            elif self.chart_type == "CHART:salary_by_position":
                sql = 'SELECT "Название_должности", "Заработная_плата" FROM "Должность" ORDER BY "Заработная_плата" DESC'
                data = execute_select(sql)
                if data:
                    names = [row["Название_должности"] for row in data]
                    salaries = [row["Заработная_плата"] for row in data]
                    ax.bar(names, salaries, color='gold')
                    ax.set_ylabel('Зарплата (руб.)')
                    ax.set_title('Зарплаты по должностям')
                    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

            elif self.chart_type == "CHART:lab_tests":
                sql = 'SELECT л."Название_лаборатории", COUNT(ии."id_Изделие_Испытание") as count FROM "Лаборатория" л LEFT JOIN "Изделие_Испытание" ии ON л."id_Лаборатория" = ии."id_Лаборатория" GROUP BY л."Название_лаборатории"'
                data = execute_select(sql)
                if data:
                    names = [row["Название_лаборатории"] for row in data]
                    counts = [row["count"] for row in data]
                    wedges, texts, autotexts = ax.pie(counts, labels=names, autopct='%1.1f%%')
                    ax.set_title("Распределение испытаний по лабораториям")
                    if self.is_dark:
                        for text in texts: text.set_color('white')
                        for autotext in autotexts: autotext.set_color('white')

            elif self.chart_type == "CHART:workshop_products":
                sql = 'SELECT ц."Название_цеха", COUNT(ци."id_Изделие") as count FROM "Цех" ц LEFT JOIN "Цех_Изделие" ци ON ц."id_Цех" = ци."id_Цех" GROUP BY ц."Название_цеха"'
                data = execute_select(sql)
                if data:
                    names = [row["Название_цеха"] for row in data]
                    counts = [row["count"] for row in data]
                    ax.barh(names, counts, color='salmon')
                    ax.set_xlabel('Количество изделий')
                    ax.set_title('Изделия по цехам')

            elif self.chart_type == "CHART:director_overview":
                sql = 'SELECT "Статус", COUNT(*) as count FROM "Изделие" GROUP BY "Статус"'
                data = execute_select(sql)
                if data:
                    labels = [row["Статус"] for row in data]
                    sizes = [row["count"] for row in data]
                    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                                      colors=['#ff9999', '#66b3ff', '#99ff99'])
                    ax.set_title("Общее состояние изделий (по статусам)")
                    if self.is_dark:
                        for text in texts: text.set_color('white')
                        for autotext in autotexts: autotext.set_color('white')

            elif self.chart_type == "CHART:status_products":
                sql = 'SELECT "Статус", COUNT(*) as count FROM "Изделие" GROUP BY "Статус"'
                data = execute_select(sql)
                if data:
                    labels = [row["Статус"] for row in data]
                    counts = [row["count"] for row in data]
                    ax.bar(labels, counts, color='skyblue')
                    ax.set_ylabel('Количество изделий')
                    ax.set_title('Изделия по статусам')
                    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")

            elif self.chart_type == "CHART:tests_by_products":
                sql = 'SELECT и."Название_изделия", COUNT(ии."id_Изделие_Испытание") as count FROM "Изделие" и JOIN "Изделие_Испытание" ии ON и."id_Изделие" = ии."id_Изделие" GROUP BY и."Название_изделия"'
                data = execute_select(sql)
                if data:
                    names = [row["Название_изделия"] for row in data]
                    counts = [row["count"] for row in data]
                    ax.barh(names, counts, color='plum')
                    ax.set_xlabel('Количество испытаний')
                    ax.set_title('Испытания по типам изделий')

            elif self.chart_type == "CHART:staff_experience":
                sql = 'SELECT "Трудовой_стаж", COUNT(*) as count FROM "Сотрудник" GROUP BY "Трудовой_стаж"'
                data = execute_select(sql)
                if data:
                    labels = [f"{row['Трудовой_стаж']} лет" for row in data]
                    sizes = [row["count"] for row in data]
                    wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                    ax.set_title("Распределение сотрудников по стажу")
                    ax.axis('equal')
                    if self.is_dark:
                        for text in texts: text.set_color('white')
                        for autotext in autotexts: autotext.set_color('white')

            self.figure.tight_layout()
            self.canvas.draw()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка SQL", f"Не удалось загрузить данные:\n{e}")

    def export_chart(self):
        path, _ = QFileDialog.getSaveFileName(self, "Сохранить график", "chart.png", "PNG Image (*.png)")
        if path:
            try:
                original_color = self.figure.get_facecolor()
                self.figure.set_facecolor('white')
                ax = self.figure.gca()
                original_facecolor = ax.get_facecolor()
                if self.is_dark:
                    ax.set_facecolor('white')
                    ax.tick_params(colors='black')
                    ax.title.set_color('black')
                    ax.xaxis.label.set_color('black')
                    ax.yaxis.label.set_color('black')
                    for text in ax.texts:
                        text.set_color('black')
                self.figure.savefig(path, dpi=300, bbox_inches='tight')
                self.figure.set_facecolor(original_color)
                if self.is_dark:
                    ax.set_facecolor(original_facecolor)
                    ax.tick_params(colors='white')
                    ax.title.set_color('white')
                    ax.xaxis.label.set_color('white')
                    ax.yaxis.label.set_color('white')
                    for text in ax.texts:
                        text.set_color('white')
                QMessageBox.information(self, "OK", f"График сохранен в {path}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", f"Не удалось сохранить график:\n{e}")