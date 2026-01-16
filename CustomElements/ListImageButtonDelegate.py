from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QColor
from PyQt6.QtWidgets import QStyledItemDelegate, QStyle, QListView

from UniversalShortcuts.CustomElements.ProjectGlobals import Paths, IconType


class ListImageButtonDelegate(QStyledItemDelegate):
    def __init__(self, list):
        super().__init__()
        self.list: QListView = list
    
    def paint(self, painter, option, index):

        painter.save()

        data = index.data(Qt.ItemDataRole.UserRole)
        if not data or not isinstance(data, tuple):
            painter.restore()
            return

        image_path, text, _, _, icon_type = data
        if image_path:
            if icon_type == IconType.APP.value:
                image_path = Paths.ICON_FOLDER.value + image_path
            elif icon_type == IconType.SHORTCUT.value:
                image_path = Paths.SHORTCUT_ICON_FOLDER.value + image_path

        row_count: int = int(self.list.viewport().height() / option.rect.height())

        curr_row = int(index.row() % row_count)
        curr_column = int(index.row() / row_count)

        if row_count % 2 != 0:
            if index.row() % 2 != 0:
                painter.fillRect(option.rect, QColor("#333131"))
        else:
            if curr_row % 2 == 0 and curr_column % 2 != 0:
                painter.fillRect(option.rect, QColor("#333131"))
            elif curr_row % 2 != 0 and curr_column % 2 == 0:
                painter.fillRect(option.rect, QColor("#333131"))

        if option.state & (QStyle.StateFlag.State_MouseOver | QStyle.StateFlag.State_HasFocus):
            painter.fillRect(option.rect, QColor("#242323"))

        if image_path:
            if icon_type == IconType.APP.value:
                pixmap = QPixmap(image_path).scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            elif icon_type == IconType.SHORTCUT.value:
                pixmap = QPixmap(image_path).scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio)

            img_x = option.rect.x() + (option.rect.width() - pixmap.width()) // 2
            img_y = option.rect.y() + 10
            painter.drawPixmap(img_x, img_y, pixmap)

            text_rect = option.rect
            text_rect.setY(img_y + pixmap.height() + 5)
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)

        else:
            text_rect = option.rect
            painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(100, 100)

    def setModelData(self, editor, model, index):
        return