from PyQt6.QtCore import Qt, QSize, QAbstractItemModel
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QStyledItemDelegate


class ListImageButtonDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):

        painter.save()

        data = index.data(Qt.ItemDataRole.UserRole)
        if not data or not isinstance(data, tuple):
            painter.restore()
            return

        image_path, text = data
        image_path = f"Icons/{image_path}"

        pixmap = QPixmap(image_path).scaled(64,
                                            64,
                                            Qt.AspectRatioMode.KeepAspectRatio,
                                            Qt.TransformationMode.SmoothTransformation)

        img_x = option.rect.x() + (option.rect.width() - pixmap.width()) // 2
        img_y = option.rect.y() + 10
        painter.drawPixmap(img_x, img_y, pixmap)

        text_rect = option.rect
        text_rect.setY(img_y + pixmap.height() + 5)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(100, 120)

    def setModelData(self, editor, model, index):
        return