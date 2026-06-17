# In This Lesson We Will Be Making Popups In Python Using The Tkinter Library:
# First We Need To Import The Tkinter Library:
import tkinter as tk
from tkinter import messagebox

# Then We Need To Create A Function That Will Be Called When The Button Is Clicked:

def show_popup():
    # This Will Show A Popup With A Message:
    messagebox.showinfo("Popup Title", "This is a popup message!")

# Now We Need To Create The Main Window:

root = tk.Tk()
root.title("Popup Example")
root.geometry("300x200")

# Then We Need To Create A Button That Will Call The show_popup Function When Clicked:

popup_button = tk.Button(root, text="Show Popup", command=show_popup)
popup_button.pack(pady=50)

# Finally We Need To Start The Main Loop:

root.mainloop()