from enum import Enum

from PyQt6.QtCore import Qt, QTimer, QDir
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QWidget, QSizePolicy, QFormLayout, \
    QLineEdit, QSpacerItem, QDialogButtonBox, QMessageBox, QPushButton

from UniversalShortcuts.CustomElements.AddImageDialog import AddImageDialog
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector
from UniversalShortcuts.CustomElements.ProjectGlobals import IconType, Paths
from UniversalShortcuts.Models.IconsModel import IconsModel

class AddEditDialog(QDialog):
    class Actions(Enum):
        """
        Enum containing actions that this type of dialog can perform.
        """
        ADD = 0
        EDIT = 1

    def __init__(self, parent=None, type: IconType = IconType.APP, action: Actions = Actions.ADD, default_name: str = None, parent_default_name: str = None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.appDetector: AppDetector = AppDetector()
        self.defaultName = default_name
        self.parentDefaultName = parent_default_name
        self.shortcutIconName = None
        self.type = type
        self.dialogButtonBox: QDialogButtonBox = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        self.namePreviewLabel: QLabel = QLabel()
        self.imagePreviewLabel: QLabel = QLabel()

        self.formContentEdit = QLineEdit()
        self.formNameEdit = QLineEdit()

        if action == self.Actions.ADD:
            if type == IconType.APP:
                self.setWindowTitle("Add new App")
            elif type == IconType.SHORTCUT:
                self.setWindowTitle("Add new Shortcut")
        elif action == self.Actions.EDIT:
            if type == IconType.APP:
                self.setWindowTitle("Edit App")
            elif type == IconType.SHORTCUT:
                self.setWindowTitle("Edit Shortcut")

        self.setupUi(type, action)
        self.configure(action, type)

        print("Add Edit Dialog: ImagePreviewLabel:", )

    def configure(self, action:Actions = Actions.ADD, type: IconType = IconType.APP):
        if action == self.Actions.ADD and type == IconType.APP:
                self.detectionTimer = QTimer(self)
                self.detectionTimer.timeout.connect(self.detect)
                self.detectionTimer.start(500)
        elif action == self.Actions.EDIT:
            if self.defaultName:
                img_name, icon_name, content = IconsModel().get_item(self.defaultName)
                self.namePreviewLabel.setText(icon_name)
                self.formNameEdit.setText(icon_name)
                if img_name:
                    icon_pmap = QPixmap()
                    if type == IconType.APP:
                        icon_pmap.load(Paths.ICON_FOLDER.value + img_name)
                        self.imagePreviewLabel.setPixmap(icon_pmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                    elif type == IconType.SHORTCUT:
                        icon_pmap.load(Paths.SHORTCUT_ICON_FOLDER.value + img_name)
                        self.shortcutIconName = img_name
                        self.imagePreviewLabel.setPixmap(icon_pmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))
                if content:
                    self.formContentEdit.setText(content)
            else: self.reject()

    def setupUi(self, type: IconType = None, action: Actions = Actions.ADD):
        self.setMinimumSize(300, 168)
        self.resize(450, 230)

        labelName = None

        mainLayout = QHBoxLayout()
        mainLayout.setSpacing(20)

        # Layout to contain the QFrame widget, center it vertically and horizontally, and maintain constant size
        previewLayout = QVBoxLayout()
        # Add expanding vertical spacer before QFrame. This, together with the next spacer, will keep QFrame at a constant size.
        previewLayout.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding))

        # QFrame widget in which the app icon and name will be arranged. This gives them a border
        previewFrame = QFrame()
        previewFrame.setLayout(QVBoxLayout())
        previewFrame.layout().setSpacing(5)
        previewFrame.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
        previewFrame.setObjectName("previewFrame")
        previewFrame.setStyleSheet("""QFrame#previewFrame { border: 1px solid #c0c0c0; }""")

        previewLayout.addWidget(previewFrame)
        # Add expanding vertical spacer after QFrame. This, together with the previous spacer, will keep QFrame at a constant size
        previewLayout.addSpacerItem(QSpacerItem(0, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding))

        # Display app icon
        self.imagePreviewLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Display app name
        self.namePreviewLabel.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if labelName:
            self.namePreviewLabel.setText(labelName)

        # Add preview image and name to QFrame
        #if type == IconType.APP:
        previewFrame.layout().addWidget(self.imagePreviewLabel)
        previewFrame.layout().setAlignment(self.imagePreviewLabel, Qt.AlignmentFlag.AlignCenter)

        previewFrame.layout().addWidget(self.namePreviewLabel)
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

        # Edit line for app/shortcut name
        self.formNameEdit.setText(labelName)
        self.formNameEdit.setMaxLength(50)
        self.formNameEdit.textChanged.connect(lambda t: self.namePreviewLabel.setText(t))
        formLayout.addRow("Name", self.formNameEdit)

        # Edit line for shortcut content (keystroke)
        if type == IconType.SHORTCUT:
            formLayout.addRow("Key Combination", self.formContentEdit)

        # Select Image button for shortcut icon
        if type == IconType.SHORTCUT:
            formSelectImageBtn = QPushButton()
            formSelectImageBtn.setText("Select..")
            formSelectImageBtn.clicked.connect(self.on_select_image_btn_clicked)
            formLayout.addRow("Select Icon", formSelectImageBtn)

        # Layout that encapsulates both the form layout created above and the QDialogButton widget at the bottom of the dialog
        formAndButtonsLayout = QVBoxLayout()
        formAndButtonsLayout.addLayout(formLayout)

        self.dialogButtonBox.accepted.connect(self.save)
        self.dialogButtonBox.destroyed.connect(self.reject)
        self.dialogButtonBox.rejected.connect(self.reject)
        formAndButtonsLayout.addWidget(self.dialogButtonBox)

        mainLayout.addLayout(formAndButtonsLayout)

        self.setLayout(mainLayout)

    def on_select_image_btn_clicked(self):
        addImageDialog = AddImageDialog(parent=self)
        if addImageDialog.exec() == QDialog.DialogCode.Accepted:
            self.shortcutIconName = addImageDialog.iconName
            iconPath = QDir.current().filePath("ShortcutIcons/" + self.shortcutIconName)

            pixmap = QPixmap(iconPath).scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio)
            self.imagePreviewLabel.setPixmap(pixmap)

    def detect(self):
        self.appDetector.get_active_window_name()

        if self.appDetector.process_name:
            self.defaultName = self.appDetector.process_name

            labelName: str = str(self.appDetector.process_name).removesuffix(".exe").capitalize()

            self.namePreviewLabel.setText(labelName)
            self.formNameEdit.setText(labelName)
            self.imagePreviewLabel.setPixmap(self.appDetector.icon_pmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))

            self.appDetector.clear()

    def save(self):

        icon_name: str = self.namePreviewLabel.text()
        icon_img: QPixmap = self.imagePreviewLabel.pixmap()
        content: str = None
        if self.type == IconType.SHORTCUT:
            content: str = self.formContentEdit.text()
        imgFileName: str = self.namePreviewLabel.text()

        if icon_name and ((self.type == IconType.APP and imgFileName) or
                (self.type == IconType.SHORTCUT and content and self.parentDefaultName)):
            if self.type == IconType.APP:
                imgFileName = self.defaultName.removesuffix(".exe")
                imgFileName = f"{imgFileName}.png"

            is_ok = True

            if self.type == IconType.SHORTCUT:
                self.defaultName = str.join("-", (self.parentDefaultName, icon_name.replace(" ", "-").lower()))
                imgFileName = self.shortcutIconName

            if IconsModel().exists(self.defaultName):
                msgBox = QMessageBox()
                msgBox.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
                msgBox.setWindowTitle("Item Conflict")
                msgBox.setText("Item already exists.\nWould you like to overwrite it?")
                msgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                ret_val = msgBox.exec()
                if ret_val == QMessageBox.StandardButton.Yes:
                    is_ok = True
                else:
                    is_ok = False

            if is_ok:
                IconsModel().add_item(img_file_name=imgFileName,
                                      default_name=self.defaultName, 
                                      type=self.type, icon_name=icon_name,
                                      content=content,
                                      parent_id=self.parentDefaultName)

                if self.type == IconType.APP:
                    icon_img.save(Paths.ICON_FOLDER.value + imgFileName)
                self.accept()
        else:
            if not self.defaultName and self.type == IconType.APP:
                error_msg: str = "Please select an application!"
            elif not self.parentDefaultName and self.type == IconType.SHORTCUT:
                error_msg: str = "Cannot find Shortcut parent!"
            elif not imgFileName:
                error_msg: str = "Please fill in the name field!"
            elif not icon_img and self.type == IconType.APP:
                error_msg: str = "Please provide an image!"
            elif not content:
                error_msg: str = "Please enter a key combination!"
            else:
                error_msg: str = "Unknown error!"
            QMessageBox.critical(self, "Error!", error_msg)