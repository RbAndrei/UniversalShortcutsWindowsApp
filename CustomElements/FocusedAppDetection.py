import os

import psutil
import win32gui
import win32process
from PyQt6.QtCore import QFileInfo, Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtWidgets import QWidget, QFileIconProvider, QLabel, QVBoxLayout, QDialogButtonBox, QStyleOption, \
    QStylePainter, QStyle

from UniversalShortcuts.CustomElements.Communication import Communication


class NotificationWidget(QWidget):
    def __init__(self, parent=None, model=None, communication=None):
        super().__init__(parent)

        self.model = model
        self.communication: Communication = communication

        self.hide()
        self.setStyleSheet("""
        NotificationWidget {
            background-color: rgba(0, 0, 0, 50);
            border: 1px solid;
            border-color: rgba(255, 255, 255, 50);
            border-radius: 10px;
        }
        """)

        layout = QVBoxLayout()

        self.notif_label = QLabel()
        self.notif_label.setWordWrap(True)
        self.notif_label.setAlignment(self.notif_label.alignment().AlignCenter)
        layout.addWidget(self.notif_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No)
        self.button_box.button(QDialogButtonBox.StandardButton.Yes).setText("Configure")
        self.button_box.button(QDialogButtonBox.StandardButton.Yes).clicked.connect(self.on_configure_clicked)

        self.button_box.button(QDialogButtonBox.StandardButton.No).setText("Ignore")
        self.button_box.button(QDialogButtonBox.StandardButton.No).clicked.connect(lambda: self.hide())
        layout.addWidget(self.button_box, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.setLayout(layout)

    def set_text(self, new_text):
        self.notif_label.setText(new_text)

    def set_app_name(self, app_name: str):
        app_name = app_name.removesuffix(".exe").capitalize()
        self.notif_label.setText(f"New app found:\n{app_name}")

    def on_configure_clicked(self):
        if self.model:
            self.communication.configSig.emit()


    def show_notification(self, app_name=None):
        if app_name:
            self.set_app_name(app_name)

        if self.parent():
            parent_size = self.parent().size()
            self.setFixedSize(int(parent_size.width() / 5.5), int(parent_size.height() / 6))

            x = parent_size.width() - self.width() - 20
            y = 20
            self.move(x, y)

        self.show()
        self.raise_()

    def show_custom_notification(self, new_text):
        self.set_text(new_text)

        self.show()
        self.raise_()

    def paintEvent(self, a0):
        painter = QStylePainter(self)
        option = QStyleOption()
        option.initFrom(self)
        painter.drawPrimitive(QStyle.PrimitiveElement.PE_Widget, option)

class AppDetector:
    def __init__(self):
        self.process_pid = None
        self.icon_pmap = None
        self.process_exe = None
        self.process_name = None
        self.window_title = None

        self.curr_process_name = psutil.Process().name()

    def get_active_window_name(self):
        foreground_window = win32gui.GetForegroundWindow()
        if foreground_window:
            _, pid = win32process.GetWindowThreadProcessId(foreground_window)
            try:
                process = psutil.Process(pid)

                if self.curr_process_name == process.name():
                    return

                self.process_pid = process.pid
                self.process_name = process.name()
                self.process_exe = process.exe()
                self.window_title = win32gui.GetWindowText(foreground_window)
                #print(f"Process name: {self.process_name} ||| Process EXE: {self.process_exe} ||| Process PID: {self.process_pid}")
            except psutil.Error:
                print("Unknown Process")
        else:
            print("No active window")

        self.get_active_window_icon()

    def get_active_window_icon(self):
        if not self.process_exe or not os.path.exists(self.process_exe):
            return None

        provider = QFileIconProvider()
        info = QFileInfo(self.process_exe)
        icon = QIcon(provider.icon(info))

        self.icon_pmap = icon.pixmap(256, 256)

    def clear(self):
        self.icon_pmap = None
        self.process_exe = None
        self.process_name = None
        self.window_title = None