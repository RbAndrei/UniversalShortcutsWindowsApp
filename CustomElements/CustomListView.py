from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QListView


class CustomListView(QListView):
    focusCleared = pyqtSignal()
    iconPressed = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.clearFocus()
        self.clearSelection()

    def mousePressEvent(self, e):
        cursor_pos = self.mapFromGlobal(QCursor.pos())

        index = self.indexAt(cursor_pos)

        if index.isValid():
            _, _, default_name = index.data(Qt.ItemDataRole.UserRole)
            self.iconPressed.emit(default_name, e.button().name)
        else:
            self.clearFocus()
            self.clearSelection()
            self.focusCleared.emit()

        super().mousePressEvent(e)