# In This Lesson We Will Be Making A Custom Popup Window To Show Messages To The User:
import tkinter as tk

class CustomPopup(tk.Toplevel):
    def __init__(self, master, title, message):
        super().__init__(master)
        self.title(title)
        self.geometry("300x150")
        self.resizable(False, False)

        # Message label
        message_label = tk.Label(self, text=message, font=("Arial", 12), wraplength=280)
        message_label.pack(pady=20)

        # OK button
        ok_button = tk.Button(self, text="OK", command=self.destroy)
        ok_button.pack(pady=10)
# Example usage:

root = tk.Tk()
root.withdraw()  # Hide the main window
popup = CustomPopup(root, "Hello!", "This is a custom popup message.")
popup.mainloop()