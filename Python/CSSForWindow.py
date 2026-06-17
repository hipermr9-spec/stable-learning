# window css for exe:
import tkinter as tk

def create_window():
    window = tk.Tk()
    window.title("Styled Window")
    window.geometry("400x300")
    window.configure(bg="#000000")  # Set background color

    label = tk.Label(window, text="Welcome to the Styled Window!", font=("Arial", 16), bg="#2b2b2b", fg="white")
    label.pack(pady=20)

    button = tk.Button(window, text="Click Me", font=("Arial", 12), bg="#4CAF50", fg="white", padx=10, pady=5)
    button.pack(pady=10)

    window.mainloop()

if __name__ == "__main__":
    create_window()