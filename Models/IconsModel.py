import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem
from PyQt6.QtSql import QSqlQuery, QSqlDatabase, QSql
from PyQt6.QtWidgets import QMessageBox


class IconsModel(QStandardItemModel):
    def __init__(self):
        super().__init__()
        self.db: QSqlDatabase = QSqlDatabase()

    def init_database(self):
        self.db = QSqlDatabase.addDatabase("QSQLITE")
        self.db.setDatabaseName("Data/mydatabase.db")
        if not self.db.open():
            QMessageBox.critical(
                None,
                "Universal Shortcuts - Error!",
                "Database Error: %s" % self.db.lastError().databaseText()
            )
            sys.exit(1)

    def add_item(self, file_name: str, icon_name: str, default_name: str, type: str):
        query = QSqlQuery()

        sql = """
        INSERT INTO Icons (ImageName, IconName, DefaultName, Type) 
            VALUES (:file_name, :icon_name, :default_name, :type )
            ON CONFLICT (DefaultName) DO UPDATE SET
                ImageName = excluded.ImageName,
                IconName = excluded.IconName,
                DefaultName = excluded.DefaultName,
                Type = excluded.Type;
        """

        query.prepare(sql)
        query.bindValue(':file_name', file_name)
        query.bindValue(':icon_name', icon_name)
        query.bindValue(':default_name', default_name)
        query.bindValue(':type', type)

        if not query.exec():
            print("Error inserting/replacing element:", query.lastError().text())

        self.db.commit()

    def exists(self, default_name: str) -> bool:
        result: bool = False
        sql = """
        SELECT EXISTS(
            SELECT 1 FROM Icons WHERE DefaultName = (:name)
        )
        """

        query = QSqlQuery()
        query.prepare(sql)
        query.bindValue(":name", default_name)

        if not query.exec():
            print("Error checking element:", query.lastError().text())

        if query.next():
            result = query.value(0)

        return result

    def create_icons_table(self):
        query = QSqlQuery()

        sql = """
        CREATE TABLE IF NOT EXISTS Icons (
            IconID INTEGER PRIMARY KEY,
            ImageName VARCHAR(50),
            IconName VARCHAR(50) NOT NULL,
            DefaultName VARCHAR(50) NOT NULL,
            Type VARCHAR(50),
            Content VARCHAR(50),
            ListIndex INTEGER,
            ParentID INTEGER,
            FOREIGN KEY (ParentID) REFERENCES Icons(IconID)
        )
        """
        if not query.exec(sql):
            print("Error creating table:", query.lastError().text())

        sql = """
        CREATE UNIQUE INDEX IF NOT EXISTS default_name ON Icons (DefaultName)
        """

        if not query.exec(sql):
            print("Error creating unique index:", query.lastError().text())