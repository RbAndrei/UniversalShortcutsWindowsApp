import re
from time import sleep

from PyQt6.QtCore import QTimer, QCoreApplication
from ahk import AHK, Window


class ShortcutSender:
    def __init__(self):
        self.timed_out: bool = False
        self.timer: QTimer = QTimer()
        self.ahk = AHK()

    def send_shortcut(self, shortcut: str, target_pid: int, process_name: str):
        win = Window.from_pid(self.ahk, pid=target_pid)

        if not win:
            print(f"Error: Window with pid {target_pid} does not exist!")
            return
        if win.get_process_name() != process_name:
            print(f"Error: Found window doesn't match saved window!")
            return

        shortcut = shortcut.lower()

        keys = shortcut.lower()
        keys = self.wrap_function_keys(keys)

        keys = keys.replace("+", "")
        keys = keys.replace("ctrl", "^")
        keys = keys.replace("alt", "!")
        keys = keys.replace("shift", "+")
        keys = keys.replace("win", "#")

        #print(f"Sending keys: '{keys}' to '{process_name}'")

        win.activate()

        self.timed_out = False
        self.timer.timeout.connect(self.on_timer_timeout)
        self.timer.start(1)

        while not win.is_active() and not self.timed_out:
            QCoreApplication.processEvents()
            sleep(0.1)

        if not self.timed_out:
            self.ahk.send_input(keys)

    def on_timer_timeout(self):
        self.timed_out = True

    def wrap_function_keys(self, shortcut: str) -> str:
        return re.sub(r'\b(F[1-9]|F1[0-9]|F2[0-4])\b', r'{\1}', shortcut, flags=re.IGNORECASE)