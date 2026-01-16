from PyQt6.QtCore import QDir, Qt, QTimer, QSize, QModelIndex
from PyQt6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QListView, QLineEdit, QPushButton

from UniversalShortcuts.CustomElements.CustomFileSystemModel import CustomFileSystemModel
from UniversalShortcuts.CustomElements.CustomSortFilterProxyModel import CustomSortFilterProxyModel


class AddImageDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selectBtn = QPushButton()
        self.cancelBtn = QPushButton()
        self.searchBarInput = QLineEdit()
        self.iconListView = QListView()

        self.iconsPath = QDir.currentPath() + "/ShortcutIcons"

        print(self.iconsPath)

        self.filter_timer = QTimer()
        self.filter_timer.setSingleShot(True)
        self.filter_timer.timeout.connect(self.apply_filter)

        # Defining a QFileSystemModel that will point towards the ShortcutIcons directory
        self.model = CustomFileSystemModel(parent=self)
        self.model.setRootPath(self.iconsPath)
        self.model.setFilter(QDir.Filter.NoDotAndDotDot | QDir.Filter.Files)

        # Defining a QSortFilterProxyModel that will wrap the above QFileSystemModel and enable sorting and filtering functions
        self.proxyModel = CustomSortFilterProxyModel(parent=self)
        self.proxyModel.setSourceModel(self.model)
        self.proxyModel.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxyModel.setFilterKeyColumn(0)
        self.proxyModel.setDynamicSortFilter(True)

        self.iconName = None

        self.setupUi()

    def setupUi(self):
        self.setMinimumSize(300, 168)
        self.resize(350, 370)

        mainLayout = QVBoxLayout()
        mainLayout.setSpacing(20)

        # List view where all the icons will show up
        self.iconListView.setIconSize(QSize(32, 32))
        self.iconListView.setModel(self.proxyModel)
        self.iconListView.selectionModel().currentChanged.connect(self.selection_changed)

        # Set the directory that the QListView should be displaying the contents of
        # Data has to be mapped from the QFileSystemModel to the QSortFilterProxyModel
        sourceRootIndex = self.model.index(self.iconsPath)
        proxyRootIndex = self.proxyModel.mapFromSource(sourceRootIndex)

        # Check if the proxy index is valid
        if proxyRootIndex.isValid():
            self.iconListView.setRootIndex(proxyRootIndex)
        else:
            self.iconListView.setRootIndex(sourceRootIndex)
        self.iconListView.setCurrentIndex(QModelIndex())
        self.iconListView.clearSelection()

        mainLayout.addWidget(self.iconListView)

        # Search bar horizontal layout for search bar and clear button
        searchBarLayout = QHBoxLayout()

        # Search bar to narrow down icon list
        self.searchBarInput.setPlaceholderText("Search..")
        self.searchBarInput.textChanged.connect(self.schedule_filter)

        # Clear search buton
        searchClearBtn = QPushButton()
        searchClearBtn.setText("Clear")
        searchClearBtn.setDefault(False)
        searchClearBtn.setAutoDefault(False)
        searchClearBtn.clicked.connect(lambda: self.searchBarInput.clear())

        searchBarLayout.addWidget(self.searchBarInput)
        searchBarLayout.addWidget(searchClearBtn)

        mainLayout.addLayout(searchBarLayout)

        buttonLayout = QHBoxLayout()
        mainLayout.addLayout(buttonLayout)

        self.cancelBtn.setText("Cancel")
        self.cancelBtn.setDefault(False)
        self.cancelBtn.setAutoDefault(False)
        self.cancelBtn.clicked.connect(self.reject)

        buttonLayout.addWidget(self.cancelBtn)

        self.selectBtn.setText("Select")
        self.selectBtn.setDisabled(True)
        self.selectBtn.setDefault(False)
        self.selectBtn.setAutoDefault(False)
        self.selectBtn.clicked.connect(self.accept)

        buttonLayout.addWidget(self.selectBtn)

        self.setLayout(mainLayout)

    def selection_changed(self):
        self.iconName = self.iconListView.currentIndex().data(role=Qt.ItemDataRole.DisplayRole)
        self.selectBtn.setDisabled(False)

    def schedule_filter(self):
        self.filter_timer.start(300)

    def apply_filter(self):
        self.proxyModel.setFilterRegularExpression(self.searchBarInput.text())