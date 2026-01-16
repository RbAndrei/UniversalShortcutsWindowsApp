from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFileSystemModel, QPixmap, QIcon


class CustomFileSystemModel(QFileSystemModel):
    def __init__(self, parent=None):
        super().__init__(parent)

    def data(self, index, role = Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DecorationRole:
            if index.isValid():
                filePath = self.filePath(index)
                if filePath.lower().endswith(".png"):
                    pixmap = QPixmap(filePath)
                    if not pixmap.isNull():
                        icon = QIcon(pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio))
                        return icon
        return super().data(index, role)