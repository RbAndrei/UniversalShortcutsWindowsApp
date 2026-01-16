import re
from time import sleep

from PyQt6.QtCore import QTimer, QCoreApplication
from ahk import AHK, Window


class ShortcutSender:
    def __init__(self):
        self.timed_out: bool = False
        self.timer: QTimer = QTimer()
        self.timer.timeout.connect(self.on_timer_timeout)
        self.ahk = AHK()

    def send_shortcut(self, shortcut: str, target_pid: int, process_name: str):
        win = Window.from_pid(self.ahk, pid=target_pid)

        if not win:
            print(f"Error: Window with pid {target_pid} does not exist!")
            return
        if win.get_process_name() != process_name:
            print(f"Error: Found window doesn't match saved window!")
            return

        keys = shortcut.lower().replace(" ", "")
        keys = self.wrap_special_keys(keys)

        keys = keys.replace("+", "")
        keys = keys.replace("ctrl", "^")
        keys = keys.replace("alt", "!")
        keys = keys.replace("shift", "+")
        keys = keys.replace("win", "#")

        for combination in keys.split(","):
            print(f"Sending keys: '{combination}' to '{process_name}'")
            win.activate()

            self.timed_out = False
            self.timer.start(1)

            while not win.is_active() and not self.timed_out:
                QCoreApplication.processEvents()
                sleep(0.1)

            if not self.timed_out:
                if "clickleft" in combination:
                    self.ahk.click(button="left")
                elif "clickright" in combination:
                    self.ahk.click(button="right")
                elif "clickmiddle" in combination:
                    self.ahk.click(button="middle")
                else:
                    self.ahk.send_input(combination)
            sleep(0.020)

    def on_timer_timeout(self):
        self.timed_out = True

    def wrap_special_keys(self, shortcut: str) -> str:
        pattern = r'\b(' \
                  r'F[1-9]|F1[0-9]|F2[0-4]|' \
                  r'Delete|Insert|Home|End|PgUp|PgDn|' \
                  r'Up|Down|Left|Right|' \
                  r'Numpad(?:[0-9]|Add|Sub|Mult|Div|Dot|Enter|Ins|End|Down|PgDn|Left|Clear|Right|Home|Up|PgUp|Del)' \
                  r')\b'
        return re.sub(pattern, r'{\1}', shortcut, flags=re.IGNORECASE)
