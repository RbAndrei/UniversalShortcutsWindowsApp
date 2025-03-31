from typing import override

from PyQt6.QtCore import Qt, QFile
from PyQt6.QtGui import QPixmap
from PyQt6.QtSql import QSqlQuery
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QWidget, QSizePolicy, QFormLayout, \
    QLineEdit, QSpacerItem, QDialogButtonBox, QErrorMessage, QMessageBox

from UniversalShortcuts.Models.IconsModel import IconsModel


class AddNewDialog(QDialog):
    def __init__(self, parent=None, type: str = None, name: str = None, icon_pmap: QPixmap = None):
        super().__init__(parent)

        self.defaultName = name
        self.dialogButtonBox = None
        self.namePreviewLabel = None
        self.imagePreviewLabel = None
        self.setupUi(type, name, icon_pmap)

    def setupUi(self, type: str = None, name: str = None, icon_pmap: QPixmap = None):
        self.setMinimumSize(300, 168)
        self.resize(450, 230)

        labelName = name.removesuffix(".exe").capitalize()

        mainLayout = QHBoxLayout()
        mainLayout.setSpacing(20)

        # Layout to contain the QFrame widget, center it vertically and horizontally, and maintain constant size
        previewLayout = QVBoxLayout()
        # Add expanding vertical spacer before QFrame
        previewLayout.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding))

        # QFrame widget in which the app icon and name will be arranged. This gives them a border
        previewFrame = QFrame()
        previewFrame.setLayout(QVBoxLayout())
        previewFrame.layout().setSpacing(5)
        previewFrame.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
        previewFrame.setObjectName("previewFrame")
        previewFrame.setStyleSheet("""
                QFrame#previewFrame { 
                    border: 1px solid #c0c0c0; 
                }"""
                                   )

        previewLayout.addWidget(previewFrame)
        # Add expanding vertical spacer after QFrame. This will keep QFrame at a consistent size
        previewLayout.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding))

        # Display app icon
        self.imagePreviewLabel = QLabel()
        self.imagePreviewLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.imagePreviewLabel.setPixmap(icon_pmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))

        # Display app name
        self.namePreviewLabel = QLabel()
        self.namePreviewLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.namePreviewLabel.setText(labelName)

        # Add preview image and name to QFrame
        previewFrame.layout().addWidget(self.imagePreviewLabel)
        previewFrame.layout().addWidget(self.namePreviewLabel)

        previewFrame.layout().setAlignment(self.imagePreviewLabel, Qt.AlignmentFlag.AlignCenter)
        previewFrame.layout().setAlignment(self.namePreviewLabel, Qt.AlignmentFlag.AlignCenter)

        # Add preview layout to main layout
        mainLayout.addLayout(previewLayout)

        # Create separator line
        line = QWidget()
        line.setFixedWidth(2)
        line.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        line.setStyleSheet("background-color: #c0c0c0;")
        mainLayout.addWidget(line)

        # Form layout for user input fields
        formLayout = QFormLayout()

        # Edit app/shortcut name
        self.formNameEdit = QLineEdit()
        self.formNameEdit.setText(labelName)
        self.formNameEdit.setMaxLength(50)
        self.formNameEdit.textChanged.connect(lambda t: self.namePreviewLabel.setText(t))
        formLayout.addRow("Name", self.formNameEdit)

        if type == "Shortcut":
            formContentEdit = QLineEdit()
            formLayout.addRow("Key Combination", formContentEdit)

        # Layout that encapsulates both the form layout created above and the
        # QDialogButton widget at the bottom of the dialog

        formAndButtonsLayout = QVBoxLayout()
        formAndButtonsLayout.addLayout(formLayout)

        self.dialogButtonBox = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        self.dialogButtonBox.accepted.connect(self.save)
        self.dialogButtonBox.destroyed.connect(self.reject)
        self.dialogButtonBox.rejected.connect(self.reject)
        formAndButtonsLayout.addWidget(self.dialogButtonBox)

        mainLayout.addLayout(formAndButtonsLayout)

        self.setLayout(mainLayout)

    def save(self):

        icon_name: str = self.namePreviewLabel.text()
        file_name: str = self.namePreviewLabel.text()
        icon_img: QPixmap = self.imagePreviewLabel.pixmap()

        if file_name and icon_img:
            file_name = self.defaultName.removesuffix(".exe")
            file_name = f"{file_name}.png"

            is_ok = True

            if IconsModel().exists(self.defaultName):
                msgBox = QMessageBox()
                msgBox.setText("Item already exists.\nWould you like to overwrite it?")
                msgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                if msgBox.exec():
                    is_ok = True
                else:
                    is_ok = False

            if is_ok:
                IconsModel().add_item(file_name, icon_name, self.defaultName, "App")
                icon_img.save(f"Icons/{file_name}")
                self.accept()
        else:
            if not file_name:
                error_msg: str = "Please fill in the name field!"
            elif not icon_img:
                error_msg: str = "Please provide an image!"
            else:
                error_msg: str = "Unknown error!"
            QMessageBox.critical(self, "Error!", error_msg)