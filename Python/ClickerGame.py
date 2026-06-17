# Clicker Game With A Super CSS And Points System And A Shop To Buy Upgrades:
import tkinter as tk
import tkinter.ttk as ttk
import math


class ClickerGame:
    def __init__(self, master):
        self.master = master
        self.master.title("Clicker Game")
        self.master.geometry("500x400")
        # apply visual style
        self.apply_style()
        self.points = 0
        self.per_click = 1
        self.auto_clickers = 0
        self.auto_click_cost = 50
        self.multiplier_cost = 10

        # Points display
        self.points_label = ttk.Label(master, text=self._points_text(), style="Title.TLabel")
        self.points_label.pack(pady=10)

        # Stats display
        stats_frame = ttk.Frame(master)
        stats_frame.pack()
        self.per_click_label = ttk.Label(stats_frame, text=f"Per Click: {self.per_click}", style="Stat.TLabel")
        self.per_click_label.pack(side="left", padx=10)
        self.auto_click_label = ttk.Label(stats_frame, text=f"Auto Clickers: {self.auto_clickers}", style="Stat.TLabel")
        self.auto_click_label.pack(side="left", padx=10)

        # Click button
        self.click_button = ttk.Button(master, text="Click Me!", style="Super.TButton", command=self.click)
        self.click_button.pack(pady=15)

        # Shop
        shop_frame = ttk.LabelFrame(master, text="Shop", padding=(10, 10), style="Shop.TLabelframe")
        shop_frame.pack(padx=10, pady=10, fill="x")

        # Multiplier upgrade
        mult_frame = ttk.Frame(shop_frame)
        mult_frame.pack(fill="x", pady=5)
        ttk.Label(mult_frame, text="Increase per-click +1", anchor="w", style="Stat.TLabel").pack(side="left")
        self.mult_cost_label = ttk.Label(mult_frame, text=f"Cost: {self.multiplier_cost}", style="Stat.TLabel")
        self.mult_cost_label.pack(side="left", padx=6)
        self.buy_mult_button = ttk.Button(mult_frame, text="Buy", style="Super.TButton", command=self.buy_multiplier)
        self.buy_mult_button.pack(side="right")

        # Auto clicker upgrade
        auto_frame = ttk.Frame(shop_frame)
        auto_frame.pack(fill="x", pady=5)
        ttk.Label(auto_frame, text="Auto Clicker (+1/sec)", anchor="w", style="Stat.TLabel").pack(side="left")
        self.auto_cost_label = ttk.Label(auto_frame, text=f"Cost: {self.auto_click_cost}", style="Stat.TLabel")
        self.auto_cost_label.pack(side="left", padx=6)
        self.buy_auto_button = ttk.Button(auto_frame, text="Buy", style="Super.TButton", command=self.buy_auto_clicker)
        self.buy_auto_button.pack(side="right")

        # Start auto click loop
        self._running = True
        self.master.after(1000, self._auto_click)

    def _points_text(self):
        return f"Points: {self.points}"

    def apply_style(self):
        self.style = ttk.Style(self.master)
        try:
            self.style.theme_use('clam')
        except tk.TclError:
            pass

        # colors
        bg = '#0f172a'        # window background
        panel_bg = '#0b1220'  # panel background
        accent = '#7c3aed'    # primary accent
        fg = '#e6eef8'        # foreground
        muted = '#9ca3af'     # muted text

        # root background
        self.master.configure(bg=bg)

        # Labels
        self.style.configure('Title.TLabel', font=('Segoe UI', 16, 'bold'), background=bg, foreground=fg)
        self.style.configure('Stat.TLabel', font=('Segoe UI', 11), background=bg, foreground=muted)

        # Buttons
        self.style.configure('Super.TButton', font=('Segoe UI', 11, 'bold'), foreground=fg, background=accent, padding=8)
        self.style.map('Super.TButton', background=[('active', '#5b21b6'), ('disabled', '#374151')], foreground=[('disabled', '#9ca3af')])

        # Shop frame
        self.style.configure('Shop.TLabelframe', background=bg, foreground=fg)
        self.style.configure('Shop.TLabelframe.Label', background=bg, foreground=fg, font=('Segoe UI', 12, 'bold'))

    def update_ui(self):
        self.points_label.config(text=self._points_text())
        self.per_click_label.config(text=f"Per Click: {self.per_click}")
        self.auto_click_label.config(text=f"Auto Clickers: {self.auto_clickers}")
        self.mult_cost_label.config(text=f"Cost: {self.multiplier_cost}")
        self.auto_cost_label.config(text=f"Cost: {self.auto_click_cost}")

        # disable buy buttons if not enough points
        if self.points < self.multiplier_cost:
            self.buy_mult_button.config(state="disabled")
        else:
            self.buy_mult_button.config(state="normal")

        if self.points < self.auto_click_cost:
            self.buy_auto_button.config(state="disabled")
        else:
            self.buy_auto_button.config(state="normal")

    def click(self):
        self.points += self.per_click
        self.update_ui()

    def buy_multiplier(self):
        if self.points >= self.multiplier_cost:
            self.points -= self.multiplier_cost
            self.per_click += 1
            self.multiplier_cost = int(math.ceil(self.multiplier_cost * 1.5))
            self.update_ui()

    def buy_auto_clicker(self):
        if self.points >= self.auto_click_cost:
            self.points -= self.auto_click_cost
            self.auto_clickers += 1
            self.auto_click_cost = int(math.ceil(self.auto_click_cost * 1.8))
            self.update_ui()

    def _auto_click(self):
        if self._running and self.auto_clickers > 0:
            self.points += self.auto_clickers
            self.update_ui()
        self.master.after(1000, self._auto_click)

    def stop(self):
        self._running = False


if __name__ == "__main__":
    root = tk.Tk()
    game = ClickerGame(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (game.stop(), root.destroy()))
    root.mainloop()