from PyQt6.QtCore import QObject, pyqtSignal, QFile, QByteArray, QIODevice, pyqtSlot
from PyQt6.QtNetwork import QTcpSocket


class ByteStreamSender(QObject):
    done = pyqtSignal()
    progressed = pyqtSignal(int)
    errorOccurred = pyqtSignal(str)

    def __init__(self, files: list[tuple], socket: QTcpSocket ,parent=None):
        super().__init__(parent)

        self.files: list[tuple] = files
        self.socket: QTcpSocket = socket

        self.numberOfFiles: bytes = len(self.files).to_bytes(4, byteorder='big')
        self.currentFile: QFile = QFile()
        self.currentFileSize: int = 0
        self.currentFileSentBytes: int = 0
        self.bufferSize: int = 8192
        self.sendingHeader = True
        self.headerSentBytes = 0
        self.currentHeader: QByteArray = QByteArray()
        self.totalSize: int = sum (size for _, size in files)
        self.totalSent: int = 0

        self.socket.errorOccurred.connect(self.on_error_occurred)

    def start(self):
        if self.files:
            print(f"Sending number of files: {len(self.files)}")
            written = self.socket.write(self.numberOfFiles)
            if written == -1:
                self.errorOccurred.emit("Error sending number of files.")
                return
            self.socket.flush()
        self.send_next_file()

    def send_next_file(self):
        if not self.files:
            print("Done sending files.")

            self.done.emit()
            return

        filepath, filesize = self.files.pop(0)
        self.currentFile = QFile(filepath)
        if not self.currentFile.open(QIODevice.OpenModeFlag.ReadOnly):
            self.errorOccurred.emit(f"Failed to open file {filepath}")
            return

        self.currentFileSize = filesize
        self.currentFileSentBytes = 0
        self.sendingHeader = True
        self.headerSentBytes = 0
        self.currentHeader = self.create_file_header(filepath, filesize)

        self.try_send()

    def create_file_header(self, filepath: str, filesize: int):
        filename: str = filepath.split("/")[-1]
        filename_bytes = filename.encode('utf-8')
        filename_length = len(filename_bytes)
        header = (filename_length.to_bytes(4, byteorder='big') +
                  filename_bytes +
                  filesize.to_bytes(8, byteorder='big'))
        print(f"Created header containing: {filename_length}, {filename}, {filesize}.")
        return QByteArray(header)

    def try_send(self):
        if self.sendingHeader:
            self.send_header()
        else:
            self.send_file_data()

    def send_header(self):
        if self.headerSentBytes < len(self.currentHeader):
            print("Sending header data.")
            chunk: bytes = self.currentHeader[self.headerSentBytes: self.headerSentBytes + self.bufferSize]
            print(f"Chunk to write {chunk}")
            written = self.socket.write(chunk)
            if written == -1:
                self.errorOccurred.emit("Error writing header to socket.")
                return
            self.socket.flush()
            self.headerSentBytes += written

            self.on_bytes_written()
        else:
            self.sendingHeader = False
            print(f"Finished sending header.")
            self.send_file_data()

    def send_file_data(self):
        if self.currentFileSentBytes < self.currentFileSize:
            print("Sending file data.")
            chunk: bytes = self.currentFile.read(self.bufferSize)
            print(f"Read {len(chunk)} bytes from {self.currentFile.fileName()}")
            if not chunk:
                print(f"No content to read from {self.currentFile.fileName()}")
                self.currentFile.close()
                self.currentFile = None
                self.send_next_file()
                return

            written = self.socket.write(chunk)
            if written == -1:
                self.errorOccurred.emit("Error writing file data to socket.")
                return

            self.currentFileSentBytes += written
            self.totalSent += written
            self.progressed.emit(int((self.totalSent * 100) / self.totalSize))
            self.on_bytes_written()
        else:
            print(f"Finished sending {self.currentFile.fileName()}.")
            self.currentFile.close()
            self.currentFile = None
            self.send_next_file()

    def is_done(self) -> bool:
        return False

    def on_bytes_written(self):
        if self.sendingHeader:
            print(f"Sent bytes: {self.headerSentBytes} out of {len(self.currentHeader)}")
        else:
            print(f"Total data sent so far: {int((self.totalSent * 100) / self.totalSize)}%.")
        self.try_send()

    def on_error_occurred(self, e: str):
        print(f"Error in ByteStreamSender: {e}")

    @pyqtSlot(QTcpSocket.SocketError)
    def onSocketError(self, e):
        self.errorOccurred.emit(f"Socket error: {self.socket.errorString()}")