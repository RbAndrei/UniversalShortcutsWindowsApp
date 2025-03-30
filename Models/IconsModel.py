import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from PyQt6.QtSql import QSqlQuery, QSqlDatabase
from PyQt6.QtWidgets import QMessageBox


class IconsModel(QStandardItemModel):
    def __init__(self):
        super().__init__()

        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName("Data/mydatabase.db")
        if not self.db.open():
            QMessageBox.critical(
                None,
                "Universal Shortcuts - Error!",
                "Database Error: %s" % self.db.lastError().databaseText()
            )
            sys.exit(1)

    def add_item(self, image_path, text):
        item = QStandardItem()
        item.setData((image_path, text), Qt.ItemDataRole.UserRole)
        self.appendRow(item)

    def create_icons_table(self):
        createTableQuery = QSqlQuery()

        sql = """
        CREATE TABLE Icons (
            IconID INTEGER PRIMARY KEY,
            ImageName VARCHAR(50),
            Name VARCHAR(50) NOT NULL,
            Type VARCHAR(50),
            Content VARCHAR(50),
            ListIndex INTEGER,
            ParentID INTEGER,
            FOREIGN KEY (ParentID) REFERENCES Icons(IconID)
        )
        """
        if not createTableQuery.exec(sql):
            print("Error creating table ", createTableQuery.lastError().text())