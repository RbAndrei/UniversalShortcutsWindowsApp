from enum import Enum


class IconType(Enum):
    APP: str = "App"
    SHORTCUT: str = "Shortcut"

class Paths(Enum):
    ICON_FOLDER = "Icons/"