from PyQt6.QtCore import QSortFilterProxyModel, QDir
from PyQt6.QtGui import QFileSystemModel


class CustomSortFilterProxyModel(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)

    def filterAcceptsRow(self, source_row, source_parent):
        fileSystemModel = self.source_file_system_model()
        if fileSystemModel is None:
            return super().filterAcceptsRow(source_row, source_parent)

        root_path = fileSystemModel.rootPath()
        root_path = QDir(root_path).canonicalPath()
        root_path = QDir.cleanPath(root_path)

        index = fileSystemModel.index(source_row, 0, source_parent)
        current_path = fileSystemModel.filePath(index)
        current_path = QDir(current_path).canonicalPath()
        current_path = QDir.cleanPath(current_path)

        if root_path.startswith(current_path):
            return True

        return super().filterAcceptsRow(source_row, source_parent)

    def source_file_system_model(self):
        model = self.sourceModel()
        if isinstance(model, QFileSystemModel):
            return model
        return None