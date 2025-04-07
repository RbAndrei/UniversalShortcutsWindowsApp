from PyQt6.QtCore import pyqtSignal, Qt, QModelIndex
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QListView

from UniversalShortcuts.CustomElements.ListImageButtonDelegate import ListImageButtonDelegate


class CustomListView(QListView):
    focusCleared = pyqtSignal()
    iconPressed = pyqtSignal(str, str)
    emptyPressed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent=parent)
        self.clearFocus()
        self.clearSelection()

        self.setMouseTracking(True)
        self.setSpacing(0)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.setItemDelegate(ListImageButtonDelegate(list=self))
        self.setCurrentIndex(QModelIndex())

    def mousePressEvent(self, e):
        cursor_pos = self.mapFromGlobal(QCursor.pos())

        index = self.indexAt(cursor_pos)

        if not index.isValid():
            self.clearFocus()
            self.clearSelection()
            self.focusCleared.emit()

        super().mousePressEvent(e)

    def mouseReleaseEvent(self, e):
        cursor_pos = self.mapFromGlobal(QCursor.pos())
        index = self.indexAt(cursor_pos)

        if index.isValid():
            _, _, default_name, _ = index.data(Qt.ItemDataRole.UserRole)
            self.iconPressed.emit(default_name, e.button().name)
        else:
            self.emptyPressed.emit(e.button().name)

        super().mouseReleaseEvent(e)