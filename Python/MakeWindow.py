# Lesson To Do Window For EXE:
import tkinter as tk
from tkinter import messagebox

def create_window():
    window = tk.Tk()
    window.title("Lesson To Do")
    window.geometry("300x200")

    label = tk.Label(window, text="What lesson do you want to do?")
    label.pack(pady=10)

    entry = tk.Entry(window)
    entry.pack(pady=5)

    def submit():
        lesson = entry.get()
        if lesson:
            messagebox.showinfo("Lesson To Do", f"You want to do: {lesson}")
        else:
            messagebox.showwarning("Input Error", "Please enter a lesson.")

    submit_button = tk.Button(window, text="Submit", command=submit)
    submit_button.pack(pady=10)

    window.mainloop()

if __name__ == "__main__":
    create_window()

# in the next lesson, we make a css for window ui.