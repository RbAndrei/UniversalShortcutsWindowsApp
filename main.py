from enum import Enum

from PyQt6.QtCore import QTimer
from PyQt6.QtSql import QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QMainWindow, QApplication, QDialogButtonBox

from UniversalShortcuts.CustomElements.AddNewDialog import AddNewDialog
from UniversalShortcuts.CustomElements.Communication import Communication
from UniversalShortcuts.CustomElements.CustomSqlModel import CustomSqlMode
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector, NotificationWidget
from UniversalShortcuts.CustomElements.ImageLabelDelegate import ListImageButtonDelegate
from UniversalShortcuts.Models.IconsModel import IconsModel
from UniversalShortcuts.UI.MainWindow import Ui_MainWindow

class PageIndexes(Enum):
    MAIN = 0
    CONFIGS = 1

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.appDetector = AppDetector()
        self.communication = Communication()
        self.iconsModel = IconsModel()
        self.iconsModel.init_database()
        self.iconsModel.create_icons_table()

        self.model = CustomSqlMode(self)
        self.model.setTable("Icons")
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.select()

        # query = QSqlQuery()
        # query.prepare("""SELECT IconName, ImageName FROM Icons WHERE Type = 'App'""")
        # if not query.exec():
        #     print("Error model query:", query.lastError().text())
        #
        # self.model.setQuery(query)


        self.notif = NotificationWidget(parent=self, model=self.iconsModel, communication=self.communication)
        self.notif.button_box.button(QDialogButtonBox.StandardButton.No).clicked.connect(self.appDetector.clear)

        self.communication.configSig.connect(self.on_configure_clicked)

        self.iconsListView.setModel(self.model)
        self.iconsListView.setItemDelegate(ListImageButtonDelegate())

        self.modifyBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.CONFIGS.value))

        self.backToMainMenuBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value))

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.detect_and_show_app)
        self.timer.start(500)

    def detect_and_show_app(self):
        self.appDetector.get_active_window_name()

        if self.appDetector.process_name:
            self.notif.show_notification(self.appDetector.process_name)

    def on_configure_clicked(self):
        addNewDialog = AddNewDialog(self, "App", self.appDetector.process_name, self.appDetector.icon_pmap)
        addNewDialog.setWindowTitle("Add New App")
        print(addNewDialog.exec())



app = QApplication([])

window = MainWindow()
window.show()

app.exec()
