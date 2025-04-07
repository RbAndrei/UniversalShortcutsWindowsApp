import os.path
import sys

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QStandardItemModel, QStandardItem, QAction
from PyQt6.QtSql import QSqlQuery, QSqlDatabase, QSql
from PyQt6.QtWidgets import QMessageBox, QErrorMessage

from UniversalShortcuts.CustomElements.ProjectGlobals import IconType, Paths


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

        self.create_icons_table()

    def add_item(self, default_name: str, type: IconType, img_file_name: str = None, icon_name: str = None, parent_id : str = None, content : str = None):
        query = QSqlQuery()

        errMsgBox = QMessageBox()
        errMsgBox.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        errMsgBox.setStandardButtons(QMessageBox.StandardButton.Ok)
        errMsgBox.setWindowTitle("Error Adding Item")

        if type == IconType.SHORTCUT and not parent_id:
            errMsgBox.setText("Added Shortcut does not have a valid parent.")
            errMsgBox.exec()
            return

        elif type == IconType.SHORTCUT and parent_id:
            sql = """
            SELECT EXISTS (
            SELECT 1 FROM Icons WHERE DefaultName = :default_name
            )
            """
            query.prepare(sql)
            query.bindValue(":default_name", parent_id)
            if not query.exec():
                errMsgBox.setText("Query syntax error while finding parent of Shortcut:\n", query.lastError().text())
                errMsgBox.exec()
                return
            if not query.next():
                errMsgBox.setText("Error finding parent of Shortcut, nothing in query.next() idk how.")
                errMsgBox.exec()
                return

            if query.value(0) == 0:
                errMsgBox.setText(f"Parent with id {parent_id} does not exist.")
                errMsgBox.exec()
                return

        sql = """
        INSERT INTO Icons (ImageName, IconName, DefaultName, Type, ParentID, Content) 
            VALUES (:img_file_name, :icon_name, :default_name, :type, :parent_id, :content)
            ON CONFLICT (DefaultName) DO UPDATE SET
                ImageName = excluded.ImageName,
                IconName = excluded.IconName,
                DefaultName = excluded.DefaultName,
                Type = excluded.Type,
                ParentID = excluded.ParentID,
                Content = excluded.Content;
        """

        query.prepare(sql)
        query.bindValue(':img_file_name', img_file_name)
        query.bindValue(':icon_name', icon_name)
        query.bindValue(':default_name', default_name)
        query.bindValue(':type', type.value)
        query.bindValue(':parent_id', parent_id)
        query.bindValue(':content', content)

        if not query.exec():
            print("Error inserting/replacing element:", query.lastError().text())

        self.db.commit()

    def delete_item(self, default_name: str):
        sql = """SELECT ImageName FROM Icons WHERE DefaultName = :default_name"""

        query = QSqlQuery()
        query.prepare(sql)
        query.bindValue(":default_name", default_name)

        if not query.exec():
            print(f"Delete: Error finding element with DefaultName={default_name}: ", query.lastError().text())
            return

        if query.next():
            img_name = query.value(0)
        else:
            print(f"No element having default name {default_name} found.")
            return

        sql = """SELECT COUNT(*) FROM ICONS WHERE ImageName = :image_name"""

        query.clear()
        query.prepare(sql)
        query.bindValue(":image_name", img_name)

        if not query.exec():
            print(f"Image Count: Error counting rows that use {img_name}", query.lastError().text())
            return

        rowsWithImg = None
        if query.next():
            rowsWithImg = query.value(0)
        else:
            print("SELECT COUNT(*) query returned nothing.")
            return

        if rowsWithImg == 1:
            img_name = Paths.ICON_FOLDER.value + img_name
            if os.path.exists(img_name):
                os.remove(img_name)

        sql = """DELETE FROM Icons WHERE DefaultName = :default_name"""

        query.clear()
        query.prepare(sql)
        query.bindValue(":default_name", default_name)

        if not query.exec():
            print("Could not delete item: ", query.lastError().text())
            return

    def get_item(self, default_name: str) -> tuple[str, str, str]:
        sql="""SELECT ImageName, IconName, Content FROM Icons WHERE DefaultName = :default_name"""

        query = QSqlQuery()
        query.prepare(sql)
        query.bindValue(":default_name", default_name)

        if not query.exec():
            print(f"Getting item {default_name} failed: ", query.lastError().text())
            return None

        if not query.next():
            print(f"Item {default_name} could not be retrieved.")

        return query.value(0), query.value(1), query.value(2)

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
            ParentID VARCHAR(50),
            FOREIGN KEY (ParentID) REFERENCES Icons(DefaultName) ON DELETE CASCADE
        )
        """
        if not query.exec(sql):
            print("Error creating table:", query.lastError().text())

        sql = """
        CREATE UNIQUE INDEX IF NOT EXISTS default_name ON Icons (DefaultName)
        """

        if not query.exec(sql):
            print("Error creating unique index:", query.lastError().text())