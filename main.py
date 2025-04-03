from enum import Enum

from PyQt6.QtCore import QTimer, Qt, QModelIndex
from PyQt6.QtGui import QMouseEvent, QCursor
from PyQt6.QtSql import QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QMainWindow, QApplication, QAbstractItemView, QDialog, QMessageBox, QErrorMessage

from UniversalShortcuts.CustomElements.AddEditDialog import AddEditDialog
from UniversalShortcuts.CustomElements.CustomSqlModel import CustomSqlModel
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector
from UniversalShortcuts.CustomElements.ListImageButtonDelegate import ListImageButtonDelegate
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
        self.currIconName = None

        self.iconsModel = IconsModel()
        self.iconsModel.init_database()
        self.iconsModel.create_icons_table()

        self.model = CustomSqlModel(self)
        self.model.setTable("Icons")
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.select()

        self.iconsListView.setModel(self.model)
        self.iconsListView.setMouseTracking(True)
        self.iconsListView.setSpacing(0)
        self.iconsListView.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.iconsListView.setItemDelegate(ListImageButtonDelegate(list=self.iconsListView))
        self.iconsListView.setCurrentIndex(QModelIndex())
        self.iconsListView.focusCleared.connect(self.on_focus_cleared)
        self.iconsListView.iconPressed.connect(self.on_icon_pressed)

        self.modifyBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.CONFIGS.value))
        self.backToMainMenuBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value))

        self.editIconBtn.clicked.connect(self.on_edit_clicked)
        self.deleteIconBtn.clicked.connect(self.on_delete_clicked)

        self.addBtn.clicked.connect(self.on_configure_clicked)

    def on_focus_cleared(self):
        self.iconBtnsWidget.setCurrentIndex(0)

    def on_icon_pressed(self, default_name: str, mouse_button: str):
        self.iconBtnsWidget.setCurrentIndex(1)
        self.currIconName = default_name

    def on_edit_clicked(self):
        editDialog = AddEditDialog(self, type="App", action=AddEditDialog.Actions.EDIT, default_name=self.currIconName)
        if editDialog.exec():
            self.model.select()

    def on_delete_clicked(self):
        if self.currIconName:
            deleteMsgBox = QMessageBox(self)
            deleteMsgBox.layout().setAlignment(Qt.AlignmentFlag.AlignCenter)
            deleteMsgBox.setWindowTitle("Delete Diag")
            deleteMsgBox.setText(f"Delete {self.currIconName}?")

            deleteMsgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            btn_val = deleteMsgBox.exec()
            if btn_val == QMessageBox.StandardButton.Yes:
                self.iconsModel.delete_item(self.currIconName)
                self.model.select()
        else:
            QErrorMessage(self).showMessage("Nothing is selected!")

        self.currIconName = None
        self.iconBtnsWidget.setCurrentIndex(0)

    def on_configure_clicked(self):
        addNewDialog = AddEditDialog(self, type="App", action=AddEditDialog.Actions.ADD)
        addNewDialog.setWindowTitle("Add New App")
        if addNewDialog.exec():
            self.model.select()

    def mousePressEvent(self, e):
        self.iconBtnsWidget.setCurrentIndex(0)
        self.iconsListView.clearFocus()
        self.iconsListView.clearSelection()

app = QApplication([])

window = MainWindow()
window.show()

app.exec()
