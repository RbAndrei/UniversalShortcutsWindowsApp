from enum import Enum

from PyQt6.QtCore import QTimer, Qt, QModelIndex
from PyQt6.QtGui import QMouseEvent, QCursor, QAction, QIcon
from PyQt6.QtSql import QSqlTableModel, QSqlQuery
from PyQt6.QtWidgets import QMainWindow, QApplication, QAbstractItemView, QDialog, QMessageBox, QErrorMessage, QMenu

from UniversalShortcuts.CustomElements.AddEditDialog import AddEditDialog
from UniversalShortcuts.CustomElements.CustomSqlModel import CustomSqlModel
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector
from UniversalShortcuts.CustomElements.ListImageButtonDelegate import ListImageButtonDelegate
from UniversalShortcuts.CustomElements.ProjectGlobals import IconType, Paths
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
        self.currDefaultName = None
        self.currIconType: IconType = IconType.APP
        self.parentDefaultName = None

        self.iconsModel = IconsModel()
        self.iconsModel.init_database()
        self.iconsModel.create_icons_table()

        self.addNewAction = QAction("Add New")
        self.addNewAction.triggered.connect(self.on_add_new_clicked)
        self.configShortcutsAction = QAction("Configure Shortcuts")
        self.configShortcutsAction.triggered.connect(self.on_config_shortcuts_clicked)
        self.editAction = QAction("Edit")
        self.editAction.triggered.connect(self.on_edit_clicked)
        self.deleteAction = QAction("Delete")
        self.deleteAction.triggered.connect(self.on_delete_clicked)

        self.model = CustomSqlModel(self)
        self.model.setTable("Icons")
        self.model.setFilter("Type='%s'" % IconType.APP.value)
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
        self.iconsListView.emptyPressed.connect(self.on_empty_pressed)

        self.modifyBtn.clicked.connect(lambda: self.pagesWidget.setCurrentIndex(PageIndexes.CONFIGS.value))
        self.backToMainMenuBtn.clicked.connect(self.on_back_btn_clicked)

        self.shortcutConfigBtn.clicked.connect(self.on_config_shortcuts_clicked)
        self.editIconBtn.clicked.connect(self.on_edit_clicked)
        self.deleteIconBtn.clicked.connect(self.on_delete_clicked)

        self.addBtn.clicked.connect(self.on_add_new_clicked)

    def on_focus_cleared(self):
        self.iconBtnsWidget.setCurrentIndex(0)

    def on_icon_pressed(self, default_name: str, mouse_button: str):
        self.iconBtnsWidget.setCurrentIndex(1)
        self.currDefaultName = default_name

        img_name = None
        idx = self.iconsListView.indexAt(self.iconsListView.mapFromGlobal(QCursor.pos()))
        if idx.isValid():
            img_name, _, _ = idx.data(Qt.ItemDataRole.UserRole)
            img_name = Paths.ICON_FOLDER.value + img_name
            self.shortcutConfigBtn.setIcon(QIcon(img_name))
        else:
            self.shortcutConfigBtn.setIcon(QIcon())

        if mouse_button == Qt.MouseButton.RightButton.name:
            cmenu = QMenu()
            cmenu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            if self.currIconType == IconType.APP:
                cmenu.addAction(self.configShortcutsAction)
            cmenu.addAction(self.editAction)
            cmenu.addAction(self.deleteAction)

            if img_name:
                self.configShortcutsAction.setIcon(QIcon(img_name))
            else:
                self.configShortcutsAction.setIcon(QIcon())

            cmenu.exec(QCursor.pos())

    def on_empty_pressed(self, mouse_button: str):
        if mouse_button == Qt.MouseButton.RightButton.name:
            cmenu = QMenu()
            cmenu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            cmenu.addAction(self.addNewAction)
            cmenu.exec(QCursor.pos())

    def on_edit_clicked(self):
        editDialog = AddEditDialog(self, type=self.currIconType, action=AddEditDialog.Actions.EDIT, default_name=self.currDefaultName)
        if editDialog.exec():
            self.model.select()

    def on_delete_clicked(self):
        if self.currDefaultName:
            deleteMsgBox = QMessageBox(self)
            deleteMsgBox.layout().setAlignment(Qt.AlignmentFlag.AlignCenter)
            deleteMsgBox.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            deleteMsgBox.setWindowTitle("Delete Diag")
            if self.currIconType == IconType.SHORTCUT:
                deleteMsgBox.setText("Delete this Shortcut?")
            else:
                deleteMsgBox.setText("Delete this App?")

            deleteMsgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            btn_val = deleteMsgBox.exec()
            if btn_val == QMessageBox.StandardButton.Yes:
                self.iconsModel.delete_item(self.currDefaultName)
                self.model.select()
        else:
            QErrorMessage(self).showMessage("Nothing is selected!")

        self.currDefaultName = None
        self.iconBtnsWidget.setCurrentIndex(0)

    def on_add_new_clicked(self):
        addNewDialog = AddEditDialog(self, type=self.currIconType, action=AddEditDialog.Actions.ADD, parent_default_name=self.parentDefaultName)
        if addNewDialog.exec():
            self.model.select()

    def on_config_shortcuts_clicked(self):
        if self.currDefaultName and self.currIconType != IconType.SHORTCUT:
            self.model.setFilter("ParentID='%s'" % self.currDefaultName)
            self.model.select()
            self.currIconType = IconType.SHORTCUT
            self.parentDefaultName = self.currDefaultName
            self.currDefaultName = None
            self.shortcutConfigBtn.setVisible(False)
            self.iconBtnsWidget.setCurrentIndex(0)

    def on_back_btn_clicked(self):
        if self.currIconType == IconType.APP:
            self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value)
        elif self.currIconType == IconType.SHORTCUT:
            self.currIconType = IconType.APP
            self.parentDefaultName = None
            self.model.setFilter("Type='%s'" % IconType.APP.value)
            self.model.select()
            self.shortcutConfigBtn.setVisible(True)

    def mousePressEvent(self, e):
        self.iconBtnsWidget.setCurrentIndex(0)
        self.iconsListView.clearFocus()
        self.iconsListView.clearSelection()

app = QApplication([])

window = MainWindow()
window.show()

app.exec()
