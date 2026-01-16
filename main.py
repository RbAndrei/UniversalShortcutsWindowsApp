import sys
from enum import Enum

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QCursor, QAction, QIcon
from PyQt6.QtSql import QSqlTableModel
from PyQt6.QtWidgets import QMainWindow, QApplication, QMessageBox, QErrorMessage, QMenu

from UniversalShortcuts.CustomElements.AddEditDialog import AddEditDialog
from UniversalShortcuts.CustomElements.CustomSqlModel import CustomSqlModel
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector
from UniversalShortcuts.CustomElements.ProjectGlobals import IconType, Paths
from UniversalShortcuts.CustomElements.ShortcutSender import ShortcutSender
from UniversalShortcuts.CustomElements.MyTCPServer import MyTCPServer
from UniversalShortcuts.CustomElements.UDPBroadcaster import UDPBroadcaster
from UniversalShortcuts.Models.IconsModel import IconsModel
from UniversalShortcuts.UI.MainWindow import Ui_MainWindow

class PageIndexes(Enum):
    MAIN = 0
    CONFIGS = 1
    TEST = 2
    CONNECTED = 3

class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.detectTimer: QTimer = QTimer()
        self.setupUi(self)
        self.appDetector = AppDetector()

        self.currAppName = None

        self.currDefaultName = None
        self.currIconType: IconType = IconType.APP
        self.parentDefaultName = None

        self.settingsBtn.setVisible(False)

        """
        Database setup
        """
        self.iconsModel = IconsModel()
        self.iconsModel.init_database()
        self.iconsModel.create_icons_table()
        self.iconsModel.create_version_table()

        """
        WiFi communication variables
        """
        self.broadcaster = UDPBroadcaster(self)
        self.serverHandler = MyTCPServer(self, self.appDetector)
        self.serverHandler.clientConnected.connect(self.on_client_connected)
        self.serverHandler.serverClosed.connect(self.broadcaster.stop_server_broadcast)

        """
        Set up custom actions for context menus 
        """
        self.addNewAction = QAction("Add New")
        self.addNewAction.triggered.connect(self.on_add_new_clicked)
        self.configShortcutsAction = QAction("Configure Shortcuts")
        self.configShortcutsAction.triggered.connect(self.on_config_shortcuts_clicked)
        self.editAction = QAction("Edit")
        self.editAction.triggered.connect(self.on_edit_clicked)
        self.deleteAction = QAction("Delete")
        self.deleteAction.triggered.connect(self.on_delete_clicked)

        """
        Set up model for list views
        """
        self.model = CustomSqlModel(self)
        self.model.setTable("Icons")
        self.model.setEditStrategy(QSqlTableModel.EditStrategy.OnManualSubmit)
        self.model.select()

        """
        Set up list view for configuring apps and shortcuts
        """
        self.iconsListView.setModel(self.model)
        self.iconsListView.focusCleared.connect(self.on_focus_cleared)
        self.iconsListView.iconPressed.connect(self.on_icon_pressed)
        self.iconsListView.emptyPressed.connect(self.on_empty_pressed)

        """
        Set up list view for testing shortcuts
        """
        self.shortcutsListView.setModel(self.model)
        self.shortcutsListView.iconPressed.connect(self.on_shortcut_icon_pressed)

        """
        Set up navigation buttons
        """
        self.modifyBtn.clicked.connect(self.on_modify_btn_clicked)
        self.backToMainMenuBtn.clicked.connect(self.on_back_btn_clicked)
        self.connectBtn.clicked.connect(self.on_connect_btn_clicked)
        self.shortcutsBackbtn.clicked.connect(self.on_shortcuts_back_btn_clicked)
        self.connectedBackBtn.clicked.connect(self.on_connected_back_btn_clicked)

        """
        Set up buttons from configuration page
        """
        self.shortcutConfigBtn.clicked.connect(self.on_config_shortcuts_clicked)
        self.editIconBtn.clicked.connect(self.on_edit_clicked)
        self.deleteIconBtn.clicked.connect(self.on_delete_clicked)

        self.addBtn.clicked.connect(self.on_add_new_clicked)


    def on_focus_cleared(self):
        self.iconBtnsWidget.setCurrentIndex(0)

    def on_shortcut_icon_pressed(self, default_name: str, mouse_button: str):
        idx = self.shortcutsListView.indexAt(self.shortcutsListView.mapFromGlobal(QCursor.pos()))

        if idx.isValid():
            _, _, _, content, _ = idx.data(Qt.ItemDataRole.UserRole)
            ShortcutSender().send_shortcut(content, self.appDetector.process_pid, self.appDetector.process_name)


    def on_icon_pressed(self, default_name: str, mouse_button: str):
        self.iconBtnsWidget.setCurrentIndex(1)
        self.currDefaultName = default_name

        img_name = None
        idx = self.iconsListView.indexAt(self.iconsListView.mapFromGlobal(QCursor.pos()))
        if idx.isValid():
            img_name, _, _, _, icon_type = idx.data(Qt.ItemDataRole.UserRole)
            if icon_type == IconType.APP.value:
                img_name = Paths.ICON_FOLDER.value + img_name
                self.shortcutConfigBtn.setIcon(QIcon(img_name))
                self.editIconBtn.setIcon(QIcon())
            elif icon_type == IconType.SHORTCUT.value:
                img_name = Paths.SHORTCUT_ICON_FOLDER.value + img_name
                self.shortcutConfigBtn.setIcon(QIcon())
                self.editIconBtn.setIcon(QIcon(img_name))
        else:
            self.shortcutConfigBtn.setIcon(QIcon())
            self.editIconBtn.setIcon(QIcon())

        if mouse_button == Qt.MouseButton.RightButton.name:
            cmenu = QMenu()
            cmenu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            if self.currIconType == IconType.APP:
                cmenu.addAction(self.configShortcutsAction)
            cmenu.addAction(self.editAction)
            cmenu.addAction(self.deleteAction)

            if img_name and self.currIconType == IconType.APP:
                self.configShortcutsAction.setIcon(QIcon(img_name))
                self.editAction.setIcon(QIcon())
            else:
                self.configShortcutsAction.setIcon(QIcon())
                self.editAction.setIcon(QIcon(img_name))

            cmenu.exec(QCursor.pos())

    def on_empty_pressed(self, mouse_button: str):
        if mouse_button == Qt.MouseButton.RightButton.name:
            cmenu = QMenu()
            cmenu.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            cmenu.addAction(self.addNewAction)
            cmenu.exec(QCursor.pos())

    def on_shortcuts_back_btn_clicked(self):
        self.detectTimer.stop()
        self.currAppName = None
        self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value)

    def on_connected_back_btn_clicked(self):
        self.detectTimer.stop()
        self.pagesWidget.setCurrentIndex(PageIndexes.MAIN.value)
        self.detectTimer.disconnect()

    def on_connect_btn_clicked(self):
        self.broadcaster.start_server_broadcast()
        self.serverHandler.databaseSyncDone.connect(self.on_database_sync_done)
        self.serverHandler.start()

    def on_database_sync_done(self):
        self.pagesWidget.setCurrentIndex(PageIndexes.CONNECTED.value)
        self.detectTimer.timeout.connect(self.on_connected_timer_timeout)
        self.detectTimer.start(500)

    def on_connected_timer_timeout(self):
        old_pid = self.appDetector.process_pid
        self.appDetector.get_active_window_name()
        if old_pid != self.appDetector.process_pid:
            self.serverHandler.send_message(self.appDetector.process_name)

    def on_client_connected(self):
        self.broadcaster.stop_server_broadcast()

    def on_detect_timer_timeout(self):
        self.appDetector.get_active_window_name()
        if self.iconsModel.exists(default_name=self.appDetector.process_name):
            if self.currAppName != self.appDetector.process_name:
                self.currAppName = self.appDetector.process_name
                self.model.setFilter("ParentId='%s'" % self.currAppName)
                self.model.select()
                print(self.model.filter())
        else:
            self.currAppName = None

    def on_modify_btn_clicked(self):
        self.model.setFilter("Type='%s'" % IconType.APP.value)
        self.model.select()
        self.pagesWidget.setCurrentIndex(PageIndexes.CONFIGS.value)

    def on_edit_clicked(self):
        editDialog = AddEditDialog(self, type=self.currIconType, action=AddEditDialog.Actions.EDIT, default_name=self.currDefaultName, parent_default_name=self.parentDefaultName)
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
            self.editIconBtn.setIcon(QIcon())
            self.iconBtnsWidget.setCurrentIndex(0)

    def mousePressEvent(self, e):
        self.iconBtnsWidget.setCurrentIndex(0)
        self.iconsListView.clearFocus()
        self.iconsListView.clearSelection()

app = QApplication(sys.argv)

window = MainWindow()
window.show()

app.exec()
