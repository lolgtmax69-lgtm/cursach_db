import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QDialog, QGraphicsOpacityEffect
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve
from login_window import LoginWindow
from main_window import MainWidget


class ApplicationWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.setWindowTitle("АИС Завод транспортных машин")
        self.resize(1100, 750)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        from dialogs import AboutWidget, HelpWidget, ChangePasswordWidget

        self.main_widget = MainWidget(user_data, self)
        self.about_widget = AboutWidget(self)
        self.help_widget = HelpWidget(self)
        self.change_pass_widget = ChangePasswordWidget(user_data, self)

        self.stack.addWidget(self.main_widget)
        self.stack.addWidget(self.about_widget)
        self.stack.addWidget(self.help_widget)
        self.stack.addWidget(self.change_pass_widget)

        self.stack.setCurrentWidget(self.main_widget)

    def switch_with_animation(self, target_widget):
        current_widget = self.stack.currentWidget()

        effect_old = QGraphicsOpacityEffect(current_widget)
        current_widget.setGraphicsEffect(effect_old)
        self.anim_old = QPropertyAnimation(effect_old, b"opacity")
        self.anim_old.setDuration(200)
        self.anim_old.setStartValue(1.0)
        self.anim_old.setEndValue(0.0)
        self.anim_old.setEasingCurve(QEasingCurve.Type.OutQuad)
        self.anim_old.start()

        def on_old_finished():
            self.stack.setCurrentWidget(target_widget)

            effect_new = QGraphicsOpacityEffect(target_widget)
            target_widget.setGraphicsEffect(effect_new)
            self.anim_new = QPropertyAnimation(effect_new, b"opacity")
            self.anim_new.setDuration(300)
            self.anim_new.setStartValue(0.0)
            self.anim_new.setEndValue(1.0)
            self.anim_new.setEasingCurve(QEasingCurve.Type.OutQuad)
            self.anim_new.start()

        self.anim_old.finished.connect(on_old_finished)

    def show_about(self):
        self.switch_with_animation(self.about_widget)

    def show_help(self):
        self.switch_with_animation(self.help_widget)

    def show_change_password(self):
        self.switch_with_animation(self.change_pass_widget)

    def back_to_main(self):
        self.switch_with_animation(self.main_widget)

    def logout(self):
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    while True:
        login_dialog = LoginWindow()
        if login_dialog.exec() == QDialog.DialogCode.Accepted:
            user = login_dialog.user_data
            window = ApplicationWindow(user)
            window.show()
            app.exec()
        else:
            break

    sys.exit(0)