from operator import index

from PyQt6.QtCore import Qt
from PyQt6.QtSql import QSqlTableModel


class CustomSqlModel(QSqlTableModel):
    def data(self, idx, role = ...):
        if role == Qt.ItemDataRole.UserRole:
            image_name = super().data(self.index(idx.row(), 1))
            icon_name = super().data(self.index(idx.row(), 2))
            default_name = super().data(self.index(idx.row(), 3))
            content = super().data(self.index(idx.row(), 5))
            icon_type = super().data(self.index(idx.row(), 4))
            return image_name, icon_name, default_name, content, icon_type

        return super().data(idx, role)