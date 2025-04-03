from PyQt6.QtCore import pyqtSignal, QObject

class Communication(QObject):
    iconPressed = pyqtSignal(str, str)