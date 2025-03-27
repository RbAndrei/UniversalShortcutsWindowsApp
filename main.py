import os.path
import sys

import psutil
import timer
import win32gui
import win32process
import win32ui
from PyQt6.QtCore import QTimer, QFileInfo
from PyQt6.QtGui import QIcon, QPixmap
from PyQt6.QtSql import QSqlDatabase, QSqlQuery
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox, QFileIconProvider, QWidget, QVBoxLayout, QLabel

from UniversalShortcuts.CustomElements.ImageLabelWidget import ListImageButtonDelegate
from UniversalShortcuts.Models.IconsModel import IconsModel
from UniversalShortcuts.UI.MainWindow import Ui_MainWindow


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        model = IconsModel()

        for i in range(0, 500):
            model.addItem("Icons/app.ico", "Item %d" % i)

        self.process_name = None
        self.process_exe = None
        
        self.iconsListView.setModel(model)
        self.iconsListView.setItemDelegate(ListImageButtonDelegate())

        self.modifyBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(1))
        self.backToMainMenuBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(0))

        self.timer = QTimer(self)
        self.timer.timeout.connect(lambda: self.get_active_window_name())
        self.timer.start(500)

    def get_active_window_name(self):
        foreground_window = win32gui.GetForegroundWindow()
        if foreground_window:
            _, pid = win32process.GetWindowThreadProcessId(foreground_window)
            try:
                process = psutil.Process(pid)
                self.process_name = process.name()
                self.process_exe = process.exe()
                #window_title = win32gui.GetWindowText(foregroundWindow)
                print(f"Process name: {self.process_name}")
            except psutil.Error:
                print("Unknown Process")
        else:
            print("No active window")

        self.get_active_window_icon()

    def get_active_window_icon(self):
        """if not process_exe or not os.path.exists(process_exe):
            return None

        app_icon, _ = win32gui.ExtractIconEx(process_exe, 0, 1)
        if not app_icon:
            return None

        hd_icon = app_icon[0]
        hdc = win32ui.CreateDCFromHandle()"""

        if not self.process_exe or not os.path.exists(self.process_exe):
            return None

        provider = QFileIconProvider()
        info = QFileInfo(self.process_exe)
        icon = QIcon(provider.icon(info))

        icon_pmap = icon.pixmap(256, 256)


def create_icons_table():
    createTableQuery = QSqlQuery()

    sql = """
    CREATE TABLE Icons (
        IconID INTEGER PRIMARY KEY,
        ImageName VARCHAR(50),
        Name VARCHAR(50) NOT NULL,
        Type VARCHAR(50),
        Content VARCHAR(50),
        ListIndex INTEGER,
        ParentID INTEGER,
        FOREIGN KEY (ParentID) REFERENCES Icons(IconID)
    )
    """
    if not createTableQuery.exec(sql):
        print("Error creating table ", createTableQuery.lastError().text())


app = QApplication([])

db = QSqlDatabase.addDatabase("QSQLITE")
db.setDatabaseName("Data/mydatabase.db")
if not db.open():
    QMessageBox.critical(
        None,
        "Universal Shortcuts - Error!",
        "Database Error: %s" % db.lastError().databaseText()
    )
    sys.exit(1)

create_icons_table()

window = MainWindow()
window.show()

app.exec()
