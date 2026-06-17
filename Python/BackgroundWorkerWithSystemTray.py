import tkinter as tk
from tkinter import messagebox
import threading
import time
import pystray
from PIL import Image, ImageDraw


class BackgroundWorkerWithSystemTray:
    def __init__(self, task, callback=None):
        self.task = task
        self.callback = callback
        self.thread = None
        self.icon = None

    def start(self):
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self.run)
            self.thread.start()
            self.show_tray_icon()

    def run(self):
        result = self.task()
        if self.callback:
            self.callback(result)
        self.hide_tray_icon()

    def is_running(self):
        return self.thread is not None and self.thread.is_alive()

    def show_tray_icon(self):
        image = Image.new('RGB', (64, 64), color='blue')
        draw = ImageDraw.Draw(image)
        draw.rectangle((16, 16, 48, 48), fill='white')

        def on_open_popup(icon, item):
            # on_open_popup will be called when the user clicks "Open Popup" in the system tray menu
            print("Background task is running!")

        def on_exit(icon, item):
            self.hide_tray_icon()
            icon.stop()

        menu = pystray.Menu(
            pystray.MenuItem("Open Popup", on_open_popup),
            pystray.MenuItem("Exit", on_exit)
        )

        self.icon = pystray.Icon(
            "background_worker",
            image,
            "Background Worker",
            menu
        )

        threading.Thread(target=self.icon.run, daemon=True).start()

    def hide_tray_icon(self):
        if self.icon:
            self.icon.stop()


# Example task
def long_task():
    time.sleep(5)
    return "Task Completed!"


def on_task_complete(result):
    print(result)


# Usage
worker = BackgroundWorkerWithSystemTray(long_task, on_task_complete)
worker.start()