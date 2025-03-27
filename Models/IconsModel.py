from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem


class IconsModel(QStandardItemModel):
    def addItem(self, image_path, text):
        item = QStandardItem()
        item.setData((image_path, text), Qt.ItemDataRole.UserRole)
        self.appendRow(item)