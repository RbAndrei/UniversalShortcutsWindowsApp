from enum import Enum

from PyQt6.QtCore import QTimer, Qt, QModelIndex
from PyQt6.QtSql import QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QMainWindow, QApplication, QDialogButtonBox, QListView

from UniversalShortcuts.CustomElements.AddNewDialog import AddNewDialog
from UniversalShortcuts.CustomElements.Communication import Communication
from UniversalShortcuts.CustomElements.CustomSqlModel import CustomSqlModel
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

        self.model = CustomSqlModel(self)
        self.model.setTable("Icons")
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.select()

        self.notif = NotificationWidget(parent=self, model=self.iconsModel, communication=self.communication)
        self.notif.button_box.button(QDialogButtonBox.StandardButton.No).clicked.connect(self.appDetector.clear)

        self.communication.configSig.connect(self.on_configure_clicked)

        self.iconsListView.setModel(self.model)
        self.iconsListView.setMouseTracking(True)
        self.iconsListView.setSpacing(0)
        self.iconsListView.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.iconsListView.setItemDelegate(ListImageButtonDelegate(self.iconsListView))

        self.modifyBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.CONFIGS.value))
        self.backToMainMenuBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value))

        self.addBtn.clicked.connect(self.on_configure_clicked)

    def on_configure_clicked(self):
        addNewDialog = AddNewDialog(self, "App")
        addNewDialog.setWindowTitle("Add New App")
        if addNewDialog.exec():
            self.model.select()

app = QApplication([])

window = MainWindow()
window.show()

app.exec()
