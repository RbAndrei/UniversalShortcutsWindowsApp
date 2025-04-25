from PyQt6.QtCore import QTimer
from PyQt6.QtNetwork import QUdpSocket, QHostAddress, QNetworkInterface, QAbstractSocket, QNetworkAddressEntry


class UDPBroadcaster(QUdpSocket):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer()
        self.timer.timeout.connect(self.send_broadcast)
        self.counter = 1

    def start_server_broadcast(self):
        self.timer.start(2000)

    def stop_server_broadcast(self):
        self.timer.stop()
        print("Broadcast stopped.")

    def send_broadcast(self):
        msg = b"UNIVERSAL_SHORTCUTS_SERVER\n"
        port = 15200
        for address in self.get_broadcast_address():
            self.writeDatagram(msg, address, port)
            print(f"Sent message on {address.toString()} at port {port}")
        self.counter += 1

    def get_broadcast_address(self):
        addresses = []
        for interface in QNetworkInterface.allInterfaces():
            if interface.flags() & QNetworkInterface.InterfaceFlag.IsRunning and not interface.flags() & QNetworkInterface.InterfaceFlag.IsLoopBack:
                for address in interface.addressEntries():
                    if address.ip().protocol() == QAbstractSocket.NetworkLayerProtocol.IPv4Protocol:
                        addresses.append(address.broadcast())
        if not addresses:
            return QHostAddress.SpecialAddress.Broadcast

        return addresses