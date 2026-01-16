import os.path

from PyQt6.QtCore import pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QMovie
from PyQt6.QtNetwork import QTcpServer, QTcpSocket, QHostAddress
from PyQt6.QtWidgets import QMessageBox, QLabel, QProgressBar, QApplication

from UniversalShortcuts.CustomElements.ByteStreamSender import ByteStreamSender
from UniversalShortcuts.CustomElements.FocusedAppDetection import AppDetector
from UniversalShortcuts.CustomElements.ProjectGlobals import MessageTypes, IconType
from UniversalShortcuts.CustomElements.ShortcutSender import ShortcutSender
from UniversalShortcuts.Models.IconsModel import IconsModel


class MyTCPServer(QTcpServer):
    clientConnected = pyqtSignal()
    serverClosed = pyqtSignal()
    databaseSyncDone = pyqtSignal()

    def __init__(self, parent=None, app_detector: AppDetector=None):
        super().__init__(parent)
        self.clientSocket = QTcpSocket(parent)
        self.isAuthenticated: bool = False
        self.isSynced: bool = False
        self.appDetector = app_detector

        self.newConnection.connect(self.on_new_connection)

        self.blockingMsgBox = QMessageBox(parent)
        self.tokenMsgBox = QMessageBox(parent)
        self.syncProgressBox = QMessageBox(parent)
        self.progressBar: QProgressBar = QProgressBar()
        self.setup_message_boxes()


    def start(self, host=QHostAddress.SpecialAddress.AnyIPv4, port=15200):
        self.isAuthenticated = False
        self.isSynced = False
        self.close()
        if not self.listen(host, port):
            print(f"Server listening failed on {self.serverAddress().toString()}:{self.serverPort()}")
        else:
            print(f"Server started listening on {self.serverAddress().toString()}:{self.serverPort()}")
            self.blockingMsgBox.exec()

    def on_new_connection(self):
        self.blockingMsgBox.close()
        print(f"New connection available.")
        self.clientSocket = self.nextPendingConnection()
        print(f"Socket is now: {self.clientSocket.state()}, {self.clientSocket.peerName()}")
        self.clientSocket.readyRead.connect(self.on_ready_read)
        self.clientConnected.emit()

    def on_ready_read(self):
        while self.clientSocket.bytesAvailable():
            data = self.clientSocket.readAll().data().decode()
            print(f"Received {data}."
                  f"\n      Is synced: {self.isSynced}. Is Authenticated: {self.isAuthenticated}")
            if not self.isAuthenticated:
                if data.split(":")[0] == MessageTypes.HANDSHAKE_AUTH.value:
                    self.tokenMsgBox.setText(f"Please check if the following number matches\nthe number on your mobile phone.\n{data.split(":")[1]}")
                    self.tokenMsgBox.exec()
            elif not self.isSynced:
                if data.split(":")[0] == MessageTypes.DATABASE_SYNC.value:
                    if IconsModel().get_version() == int(data.split(":")[1]):
                        self.clientSocket.write(f"{MessageTypes.DATABASE_UP_TO_DATE.value}\n".encode())
                        self.setSynced(True)
                        self.databaseSyncDone.emit()
                    else:
                        self.clientSocket.write(f"{MessageTypes.DATABASE_SYNC_START.value}\n".encode())
                        self.sync_database()
            else:
                print("This is only reached if the client is authenticated and databases are synced up.")
                if self.appDetector:
                    ShortcutSender().send_shortcut(data, self.appDetector.process_pid, self.appDetector.process_name)

    def sync_database(self):
        files_to_send: list[tuple] = [
            ("Data/mydatabase.db", os.path.getsize("Data/mydatabase.db"))
        ]

        imgNamesList: list[str] = IconsModel().get_icon_images(IconType.SHORTCUT.value)
        for imgName in imgNamesList:
            filepath: str = f"ShortcutIcons/{imgName}"
            if os.path.exists(filepath):
                print(f"{filepath} exists!")
                files_to_send.append((filepath, os.path.getsize(filepath)))

        self.clientSocket.flush()
        dataSender: ByteStreamSender = ByteStreamSender(files_to_send, self.clientSocket, self.parent())
        dataSender.progressed.connect(lambda p: self.progressBar.setValue(p))
        dataSender.done.connect(lambda: self.syncProgressBox.close())
        dataSender.done.connect(lambda: self.databaseSyncDone.emit())
        dataSender.done.connect(lambda: self.setSynced(True))
        self.syncProgressBox.open()
        QApplication.processEvents()
        dataSender.start()

    def setSynced(self, is_synced: bool):
        self.isSynced = is_synced

    def send_message(self, message: str):
        print(f"Message to send: {message}")
        self.clientSocket.write(f"{message}\n".encode())
        self.clientSocket.flush()

    def on_pair_accepted(self):
        self.clientSocket.write(f"{MessageTypes.HANDSHAKE_ACK.value}\n".encode())
        self.clientSocket.flush()
        self.isAuthenticated = True
        print("Pair accepted, sending acknowledgment.")

    def on_pair_declined(self):
        self.clientSocket.write(f"{MessageTypes.HANDSHAKE_NAK.value}\n".encode())
        self.clientSocket.flush()
        self.clientSocket.close()
        self.close()
        self.isAuthenticated = False
        print("Pair declined, sending rejection.")

    def close_server(self):
        self.clientSocket.close()
        self.close()
        self.isAuthenticated = False
        self.serverClosed.emit()
        print("Server closed.")

    def setup_message_boxes(self):
        """

        """
        """ 
        Setup listen message box with throbber
        """
        self.blockingMsgBox.setWindowTitle("Listening for connection.")
        self.blockingMsgBox.setText("Waiting for mobile device to connect.")
        self.blockingMsgBox.setStandardButtons(QMessageBox.StandardButton.No)
        self.blockingMsgBox.button(QMessageBox.StandardButton.No).clicked.connect(self.close_server)
        self.blockingMsgBox.button(QMessageBox.StandardButton.No).setText("Cancel")
        # create label
        self.blockingMsgBox.setIconPixmap(QPixmap("Resources/throbber.gif"))
        # get reference to label we just created
        icon_label: QLabel = self.blockingMsgBox.findChild(QLabel, "qt_msgboxex_icon_label")
        movie = QMovie("Resources/throbber.gif")
        movie.setScaledSize(QSize(40, 40))
        setattr(self.blockingMsgBox, "icon_label", movie)
        icon_label.setMovie(movie)
        movie.start()

        """
        Setup message box with authentication token
        """
        self.tokenMsgBox.setWindowTitle("Device verification")
        self.tokenMsgBox.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        self.tokenMsgBox.button(QMessageBox.StandardButton.Yes).setText("Pair")
        self.tokenMsgBox.button(QMessageBox.StandardButton.Yes).clicked.connect(self.on_pair_accepted)
        self.tokenMsgBox.button(QMessageBox.StandardButton.No).setText("Decline")
        self.tokenMsgBox.button(QMessageBox.StandardButton.No).clicked.connect(self.on_pair_declined)

        """
        Setup message box with database sync progress
        """
        self.syncProgressBox.setWindowTitle("Database sync in progress...")
        self.syncProgressBox.setText("Please wait while the mobile database updates.")
        self.progressBar.setValue(0)
        self.progressBar.setRange(0, 100)
        self.syncProgressBox.layout().addWidget(self.progressBar)