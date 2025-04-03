from operator import index

from PyQt6.QtCore import Qt
from PyQt6.QtSql import QSqlTableModel


class CustomSqlModel(QSqlTableModel):
    def data(self, idx, role = ...):
        if role == Qt.ItemDataRole.UserRole:
            icon_name = super().data(self.index(idx.row(), 2))
            image_name = super().data(self.index(idx.row(), 1))
            default_name = super().data(self.index(idx.row(), 3))
            return image_name, icon_name, default_name

        return super().data(idx, role)