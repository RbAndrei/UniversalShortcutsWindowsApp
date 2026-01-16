from enum import Enum


class IconType(Enum):
    APP: str = "App"
    SHORTCUT: str = "Shortcut"

class Paths(Enum):
    ICON_FOLDER = "Icons/"
    SHORTCUT_ICON_FOLDER = "ShortcutIcons/"

class MessageTypes(Enum):
    SEPARATOR: str = ":"

    HANDSHAKE_AUTH: str = "handshake-auth"
    HANDSHAKE_ACK: str = "handshake-ack"
    HANDSHAKE_NAK: str = "handshake-nak"

    DATABASE_SYNC: str = "database-sync"
    DATABASE_UP_TO_DATE: str = "database-up-to-date"
    DATABASE_SYNC_START: str = "database-sync-start"