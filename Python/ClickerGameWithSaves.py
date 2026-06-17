# Clicker Game — implemented: save/load, shop upgrades, achievements, main menu
import tkinter as tk
import tkinter.ttk as ttk
import math
import json
import os
import time

SAVE_FILE = "clicker_save.json"
AUTOSAVE_INTERVAL_DEFAULT = 30
ACHIEVEMENTS = [
    {"id": "first_click", "name": "First Click", "desc": "Make your first click"},
    {"id": "score_100", "name": "Centurion", "desc": "Accumulate 100 total points"},
    {"id": "score_1000", "name": "Millennial", "desc": "Accumulate 1000 total points"},
    {"id": "first_auto", "name": "Automator", "desc": "Buy your first auto clicker"},
    {"id": "per_click_10", "name": "Power Clicker", "desc": "Reach per-click >= 10"},
]

# Programmatically generate 45 additional achievements across several milestone types
generated = []
# total points milestones (10)
total_thresholds = [50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000]
for t in total_thresholds:
    generated.append({"id": f"total_{t}", "name": f"Total {t}", "desc": f"Accumulate {t} total points"})

# per-click milestones (10)
per_click_thresholds = [2, 3, 4, 5, 8, 12, 20, 30, 50, 100]
for p in per_click_thresholds:
    generated.append({"id": f"per_click_{p}", "name": f"Per Click {p}", "desc": f"Reach per-click >= {p}"})

# auto clicker milestones (10)
auto_thresholds = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
for a in auto_thresholds:
    generated.append({"id": f"auto_{a}", "name": f"Auto {a}", "desc": f"Own at least {a} auto clickers"})

# purchase milestones (15)
purchase_thresholds = [1, 5, 10, 25, 50, 75, 100, 150, 200, 300, 400, 500, 750, 1000, 2000]
for n in purchase_thresholds:
    generated.append({"id": f"purchases_{n}", "name": f"Bought {n}", "desc": f"Buy {n} total upgrades"})

ACHIEVEMENTS += generated

# Upgrades definitions (base upgrades + 25 generated upgrades)
UPGRADE_DEFS = [
    {"id": "multiplier", "name": "Increase per-click +1", "type": "per_click_add", "amount": 1, "base_cost": 10, "scaling": 1.5},
    {"id": "big_multiplier", "name": "Increase per-click +5", "type": "per_click_add", "amount": 5, "base_cost": 100, "scaling": 1.6},
    {"id": "auto_clicker", "name": "Auto Clicker (+1/sec)", "type": "auto_add", "amount": 1, "base_cost": 50, "scaling": 1.8},
    {"id": "auto_pack", "name": "Auto Pack (+5/sec)", "type": "auto_add", "amount": 5, "base_cost": 200, "scaling": 2.0},
]

# generate 25 additional diverse upgrades
for i in range(1, 26):
    uid = f"upgrade_{i}"
    if i % 3 == 1:
        amt = max(1, i // 2)
        name = f"Power Boost +{amt}"
        typ = "per_click_add"
        base = 80 + i * 40
        scale = 1.6
    elif i % 3 == 2:
        amt = (i % 5) + 1
        name = f"Auto Boost +{amt}"
        typ = "auto_add"
        base = 120 + i * 60
        scale = 1.7
    else:
        amt = max(1, i // 3)
        name = f"Passive +{amt}/sec"
        typ = "per_second_add"
        base = 200 + i * 80
        scale = 1.8
    UPGRADE_DEFS.append({"id": uid, "name": name, "type": typ, "amount": amt, "base_cost": base, "scaling": scale})


class ClickerGameApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Clicker Game")
        self.master.geometry("580x480")
        self.apply_style()

        # persistent filename
        self.save_file = SAVE_FILE

        # game state
        self.reset_state()

        # settings
        self.autosave = True
        self.autosave_interval = AUTOSAVE_INTERVAL_DEFAULT

        # achievements
        self.unlocked_achievements = set()

        # UI notification
        self.notification_var = tk.StringVar(value="")

        # purchased upgrades tracking and passive income
        self.purchased_upgrades = {}
        self.passive_per_second = 0
        # UI widgets for upgrades
        self.upgrade_widgets = {}

        # build UI frames
        self.build_menu_frame()
        self.build_game_frame()
        self.build_settings_frame()
        self.build_achievements_frame()

        # auto click loop control (initialize before showing menu)
        self._auto_click_after_id = None

        # start at main menu
        self.show_menu()

        # autosave scheduling
        self._autosave_after_id = None
        if self.autosave:
            self.schedule_autosave()

        # auto click loop control
        self._auto_click_after_id = None

    def reset_state(self):
        self.points = 0
        self.total_points = 0
        self.per_click = 1
        self.auto_clickers = 0
        self.auto_click_cost = 50
        self.multiplier_cost = 10
        self.big_mult_cost = 100
        self.auto_pack_cost = 200
        self.purchased_upgrades = {}
        self.passive_per_second = 0

    def apply_style(self):
        self.style = ttk.Style(self.master)
        try:
            self.style.theme_use('clam')
        except tk.TclError:
            pass

        # theme colors
        bg = '#0f172a'
        accent = '#7c3aed'
        fg = '#e6eef8'
        muted = '#9ca3af'

        self.master.configure(bg=bg)
        self.style.configure('Title.TLabel', font=('Segoe UI', 18, 'bold'), background=bg, foreground=fg)
        self.style.configure('Stat.TLabel', font=('Segoe UI', 11), background=bg, foreground=muted)
        self.style.configure('Super.TButton', font=('Segoe UI', 11, 'bold'), foreground=fg, background=accent, padding=8)
        self.style.map('Super.TButton', background=[('active', '#5b21b6'), ('disabled', '#374151')], foreground=[('disabled', '#9ca3af')])
        self.style.configure('Shop.TLabelframe', background=bg, foreground=fg)
        self.style.configure('Shop.TLabelframe.Label', background=bg, foreground=fg, font=('Segoe UI', 12, 'bold'))

    # ---------- frames ----------
    def build_menu_frame(self):
        self.menu_frame = ttk.Frame(self.master, padding=20)
        ttk.Label(self.menu_frame, text="Clicker Game", style='Title.TLabel').pack(pady=8)
        ttk.Label(self.menu_frame, text="Save, Shop, Achievements", style='Stat.TLabel').pack(pady=6)
        ttk.Button(self.menu_frame, text="New Game", style='Super.TButton', command=self.new_game).pack(fill='x', padx=40, pady=6)
        ttk.Button(self.menu_frame, text="Load Game", style='Super.TButton', command=self.load_and_start).pack(fill='x', padx=40, pady=6)
        ttk.Button(self.menu_frame, text="Settings", style='Super.TButton', command=self.show_settings).pack(fill='x', padx=40, pady=6)
        ttk.Button(self.menu_frame, text="Achievements", style='Super.TButton', command=self.show_achievements).pack(fill='x', padx=40, pady=6)
        ttk.Button(self.menu_frame, text="Quit", style='Super.TButton', command=self.master.destroy).pack(fill='x', padx=40, pady=6)

    def build_game_frame(self):
        self.game_frame = ttk.Frame(self.master, padding=10)

        # top: points and stats
        self.points_label = ttk.Label(self.game_frame, text=self._points_text(), style='Title.TLabel')
        self.points_label.pack(pady=6)

        stats_frame = ttk.Frame(self.game_frame)
        stats_frame.pack()
        self.per_click_label = ttk.Label(stats_frame, text=f"Per Click: {self.per_click}", style='Stat.TLabel')
        self.per_click_label.pack(side='left', padx=10)
        self.auto_click_label = ttk.Label(stats_frame, text=f"Auto Clickers: {self.auto_clickers}", style='Stat.TLabel')
        self.auto_click_label.pack(side='left', padx=10)
        self.passive_label = ttk.Label(stats_frame, text=f"Passive/sec: {self.passive_per_second}", style='Stat.TLabel')
        self.passive_label.pack(side='left', padx=10)

        # click button
        self.click_button = ttk.Button(self.game_frame, text="Click Me!", style='Super.TButton', command=self.click)
        self.click_button.pack(pady=12)

        # shop (dynamic, scrollable)
        shop_frame = ttk.LabelFrame(self.game_frame, text="Shop", padding=(6, 6), style='Shop.TLabelframe')
        shop_frame.pack(padx=10, pady=10, fill='both', expand=False)

        canvas = tk.Canvas(shop_frame, bg=self.master.cget('bg'), highlightthickness=0)
        scrollbar = ttk.Scrollbar(shop_frame, orient='vertical', command=canvas.yview)
        inner = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=inner, anchor='nw')

        def _on_frame_config(event):
            canvas.configure(scrollregion=canvas.bbox('all'))

        inner.bind('<Configure>', _on_frame_config)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # populate upgrades from definitions
        for upg in UPGRADE_DEFS:
            uframe = ttk.Frame(inner)
            uframe.pack(fill='x', pady=3, padx=4)
            ttk.Label(uframe, text=upg['name'], style='Stat.TLabel').pack(side='left')
            cost_lbl = ttk.Label(uframe, text=f"Cost: {self.get_upgrade_cost(upg)}", style='Stat.TLabel')
            cost_lbl.pack(side='left', padx=6)
            count_lbl = ttk.Label(uframe, text=f"Owned: {self.purchased_upgrades.get(upg['id'], 0)}", style='Stat.TLabel')
            count_lbl.pack(side='left', padx=6)
            buy_btn = ttk.Button(uframe, text="Buy", style='Super.TButton', command=(lambda uid=upg['id']: self.buy_upgrade(uid)))
            buy_btn.pack(side='right')
            self.upgrade_widgets[upg['id']] = {'cost_label': cost_lbl, 'buy_button': buy_btn, 'count_label': count_lbl, 'def': upg}

        # bottom controls
        controls = ttk.Frame(self.game_frame)
        controls.pack(pady=8, fill='x')
        ttk.Button(controls, text="Save", style='Super.TButton', command=self.save_game).pack(side='left', padx=6)
        ttk.Button(controls, text="Load", style='Super.TButton', command=self.load_game).pack(side='left', padx=6)
        ttk.Button(controls, text="Menu", style='Super.TButton', command=self.show_menu).pack(side='right', padx=6)
        ttk.Button(controls, text="Achievements", style='Super.TButton', command=self.show_achievements).pack(side='right', padx=6)

        # notification
        self.notification_label = ttk.Label(self.game_frame, textvariable=self.notification_var, style='Stat.TLabel')
        self.notification_label.pack(pady=6)

    def build_settings_frame(self):
        self.settings_frame = ttk.Frame(self.master, padding=12)
        ttk.Label(self.settings_frame, text="Settings", style='Title.TLabel').pack(pady=6)

        # autosave toggle
        self.autosave_var = tk.BooleanVar(value=self.autosave)
        ttk.Checkbutton(self.settings_frame, text="Enable autosave", variable=self.autosave_var, command=self.toggle_autosave).pack(pady=6)

        # autosave interval
        ttk.Label(self.settings_frame, text="Autosave interval (seconds)", style='Stat.TLabel').pack(pady=4)
        intervals = ["5", "10", "15", "30", "60"]
        self.interval_var = tk.StringVar(value=str(self.autosave_interval))
        self.interval_combo = ttk.Combobox(self.settings_frame, values=intervals, textvariable=self.interval_var, state='readonly')
        self.interval_combo.pack()
        ttk.Button(self.settings_frame, text="Apply", style='Super.TButton', command=self.apply_settings).pack(pady=8)
        ttk.Button(self.settings_frame, text="Back", style='Super.TButton', command=self.show_menu).pack(pady=2)

    def build_achievements_frame(self):
        # Scrollable achievements list
        self.achievements_frame = ttk.LabelFrame(self.master, text="Achievements", padding=6, style='Shop.TLabelframe')

        container = ttk.Frame(self.achievements_frame)
        container.pack(fill='both', expand=True)

        canvas = tk.Canvas(container, bg=self.master.cget('bg'), highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        inner = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=inner, anchor='nw')

        def _on_frame_config(event):
            canvas.configure(scrollregion=canvas.bbox('all'))

        inner.bind('<Configure>', _on_frame_config)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # populate achievement rows inside the inner frame
        self.achievement_items = {}
        for a in ACHIEVEMENTS:
            row = ttk.Frame(inner)
            row.pack(fill='x', pady=2, padx=6)
            name = ttk.Label(row, text=a.get('name', a.get('id')), style='Stat.TLabel')
            name.pack(side='left')
            status = ttk.Label(row, text='Locked', style='Stat.TLabel')
            status.pack(side='right')
            self.achievement_items[a['id']] = status

        # back button at bottom
        ttk.Button(self.achievements_frame, text="Back", style='Super.TButton', command=self.show_menu).pack(pady=8)

    # ---------- navigation ----------
    def hide_all_frames(self):
        for f in [self.menu_frame, self.game_frame, self.settings_frame, self.achievements_frame]:
            f.pack_forget()

    def show_menu(self):
        self.hide_all_frames()
        self.menu_frame.pack(expand=True, fill='both')
        # stop auto click loop when in menu
        self.stop_auto_click()

    def show_game(self):
        self.hide_all_frames()
        self.game_frame.pack(expand=True, fill='both')
        self.update_ui()
        # ensure auto click loop running
        self.start_auto_click()

    def show_settings(self):
        self.hide_all_frames()
        self.settings_frame.pack(expand=True, fill='both')

    def show_achievements(self):
        self.hide_all_frames()
        self.achievements_frame.pack(expand=True, fill='both')
        self.update_achievements_ui()

    # ---------- gameplay ----------
    def _points_text(self):
        return f"Points: {self.points}"

    def update_ui(self):
        self.points_label.config(text=self._points_text())
        self.per_click_label.config(text=f"Per Click: {self.per_click}")
        self.auto_click_label.config(text=f"Auto Clickers: {self.auto_clickers}")
        self.passive_label.config(text=f"Passive/sec: {self.passive_per_second}")

        # update dynamic upgrades UI
        for upg in UPGRADE_DEFS:
            wid = self.upgrade_widgets.get(upg['id'])
            if not wid:
                continue
            cost = self.get_upgrade_cost(upg)
            wid['cost_label'].config(text=f"Cost: {cost}")
            wid['count_label'].config(text=f"Owned: {self.purchased_upgrades.get(upg['id'], 0)}")
            wid['buy_button'].config(state=('normal' if self.points >= cost else 'disabled'))

    def click(self):
        self.points += self.per_click
        self.total_points += self.per_click
        self.update_ui()
        self.check_achievements()

    def buy_multiplier(self):
        if self.points >= self.multiplier_cost:
            self.points -= self.multiplier_cost
            self.per_click += 1
            self.multiplier_cost = int(math.ceil(self.multiplier_cost * 1.5))
            self.update_ui()
            self.check_achievements()

    def buy_big_multiplier(self):
        if self.points >= self.big_mult_cost:
            self.points -= self.big_mult_cost
            self.per_click += 5
            self.big_mult_cost = int(math.ceil(self.big_mult_cost * 1.6))
            self.update_ui()
            self.check_achievements()

    def buy_auto_clicker(self):
        if self.points >= self.auto_click_cost:
            self.points -= self.auto_click_cost
            self.auto_clickers += 1
            self.auto_click_cost = int(math.ceil(self.auto_click_cost * 1.8))
            self.update_ui()
            self.check_achievements()

    def buy_auto_pack(self):
        if self.points >= self.auto_pack_cost:
            self.points -= self.auto_pack_cost
            self.auto_clickers += 5
            self.auto_pack_cost = int(math.ceil(self.auto_pack_cost * 2.0))
            self.update_ui()
            self.check_achievements()

    # Generic upgrade helpers
    def get_upgrade_by_id(self, uid):
        for upg in UPGRADE_DEFS:
            if upg['id'] == uid:
                return upg
        return None

    def get_upgrade_cost(self, upg):
        if isinstance(upg, str):
            upg = self.get_upgrade_by_id(upg)
        if not upg:
            return float('inf')
        count = int(self.purchased_upgrades.get(upg['id'], 0))
        base = upg.get('base_cost', 999999)
        scale = upg.get('scaling', 1.5)
        return int(math.ceil(base * (scale ** count)))

    def apply_upgrade_effect(self, upg):
        typ = upg.get('type')
        amt = upg.get('amount', 1)
        if typ == 'per_click_add':
            self.per_click += amt
        elif typ == 'auto_add':
            self.auto_clickers += amt
        elif typ == 'per_second_add':
            self.passive_per_second += amt
        elif typ == 'per_click_mul':
            factor = upg.get('factor', 1.2)
            self.per_click = int(math.ceil(self.per_click * factor))
        # update UI/state
        self.update_ui()

    def buy_upgrade(self, uid):
        upg = self.get_upgrade_by_id(uid)
        if not upg:
            return
        cost = self.get_upgrade_cost(upg)
        if self.points < cost:
            self.show_notification("Not enough points")
            return
        self.points -= cost
        self.purchased_upgrades[uid] = int(self.purchased_upgrades.get(uid, 0)) + 1
        # apply effect
        self.apply_upgrade_effect(upg)
        # notify and check achievements
        self.show_notification(f"Bought {upg['name']}")
        self.check_achievements()

    # Backwards-compatible wrappers for original buttons
    def buy_multiplier(self):
        self.buy_upgrade('multiplier')

    def buy_big_multiplier(self):
        self.buy_upgrade('big_multiplier')

    def buy_auto_clicker(self):
        self.buy_upgrade('auto_clicker')

    def buy_auto_pack(self):
        self.buy_upgrade('auto_pack')

    # ---------- auto click loop ----------
    def start_auto_click(self):
        if self._auto_click_after_id is None:
            self._auto_click()

    def stop_auto_click(self):
        if self._auto_click_after_id is not None:
            try:
                self.master.after_cancel(self._auto_click_after_id)
            except Exception:
                pass
            self._auto_click_after_id = None

    def _auto_click(self):
        income = self.auto_clickers + self.passive_per_second
        if income > 0:
            self.points += income
            self.total_points += income
            self.update_ui()
            self.check_achievements()
        # schedule next tick
        self._auto_click_after_id = self.master.after(1000, self._auto_click)

    # ---------- achievements ----------
    def check_achievements(self):
        state = {
            'points': self.points,
            'total_points': self.total_points,
            'per_click': self.per_click,
            'auto_clickers': self.auto_clickers,
        }
        for a in ACHIEVEMENTS:
            aid = a['id']
            if aid in self.unlocked_achievements:
                continue
            if self._achievement_condition(aid, state):
                self.unlocked_achievements.add(aid)
                self.show_notification(f"Achievement unlocked: {a['name']}")
        self.update_achievements_ui()

    def _achievement_condition(self, aid, state):
        # legacy explicit checks
        if aid == 'first_click':
            return state['total_points'] >= 1
        if aid == 'score_100':
            return state['total_points'] >= 100
        if aid == 'score_1000':
            return state['total_points'] >= 1000
        if aid == 'first_auto':
            return state['auto_clickers'] >= 1
        if aid == 'per_click_10':
            return state['per_click'] >= 10

        # dynamic pattern checks: total_N, per_click_N, auto_N, purchases_N
        try:
            if aid.startswith('total_'):
                thresh = int(aid.split('_', 1)[1])
                return state['total_points'] >= thresh
            if aid.startswith('per_click_'):
                thresh = int(aid.split('_', 1)[1])
                return state['per_click'] >= thresh
            if aid.startswith('auto_'):
                thresh = int(aid.split('_', 1)[1])
                return state['auto_clickers'] >= thresh
            if aid.startswith('purchases_'):
                thresh = int(aid.split('_', 1)[1])
                purchased_total = sum(self.purchased_upgrades.values())
                return purchased_total >= thresh
        except Exception:
            return False
        return False

    def update_achievements_ui(self):
        for a in ACHIEVEMENTS:
            status = self.achievement_items.get(a['id'])
            if not status:
                continue
            if a['id'] in self.unlocked_achievements:
                status.config(text='Unlocked')
            else:
                status.config(text='Locked')

    # ---------- save/load ----------
    def save_game(self):
        data = {
            'points': self.points,
            'total_points': self.total_points,
            'per_click': self.per_click,
            'auto_clickers': self.auto_clickers,
            'auto_click_cost': self.auto_click_cost,
            'multiplier_cost': self.multiplier_cost,
            'big_mult_cost': self.big_mult_cost,
            'auto_pack_cost': self.auto_pack_cost,
            'purchased_upgrades': self.purchased_upgrades,
            'passive_per_second': self.passive_per_second,
            'unlocked_achievements': list(self.unlocked_achievements),
            'autosave': self.autosave,
            'autosave_interval': self.autosave_interval,
        }
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2)
            self.show_notification(f"Saved to {self.save_file}")
        except Exception as e:
            self.show_notification(f"Save failed: {e}")

    def load_game(self):
        if not os.path.exists(self.save_file):
            self.show_notification("No save file found")
            return
        try:
            with open(self.save_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            self.show_notification(f"Load failed: {e}")
            return
        # apply values with safe defaults
        self.points = int(data.get('points', self.points))
        self.total_points = int(data.get('total_points', self.total_points))
        self.per_click = int(data.get('per_click', self.per_click))
        self.auto_clickers = int(data.get('auto_clickers', self.auto_clickers))
        self.auto_click_cost = int(data.get('auto_click_cost', self.auto_click_cost))
        self.multiplier_cost = int(data.get('multiplier_cost', self.multiplier_cost))
        self.big_mult_cost = int(data.get('big_mult_cost', self.big_mult_cost))
        self.auto_pack_cost = int(data.get('auto_pack_cost', self.auto_pack_cost))
        self.purchased_upgrades = {k: int(v) for k, v in data.get('purchased_upgrades', {}).items()} if data.get('purchased_upgrades') else {}
        self.passive_per_second = float(data.get('passive_per_second', self.passive_per_second))
        self.unlocked_achievements = set(data.get('unlocked_achievements', []))
        self.autosave = bool(data.get('autosave', self.autosave))
        self.autosave_interval = int(data.get('autosave_interval', self.autosave_interval))
        self.update_ui()
        self.update_achievements_ui()
        self.show_notification(f"Loaded from {self.save_file}")

    def load_and_start(self):
        self.load_game()
        self.show_game()

    def delete_save_file(self):
        try:
            if os.path.exists(self.save_file):
                os.remove(self.save_file)
                self.show_notification("Save file deleted")
            else:
                self.show_notification("No save file to delete")
        except Exception as e:
            self.show_notification(f"Delete failed: {e}")

    # ---------- autosave scheduling ----------
    def schedule_autosave(self):
        if self._autosave_after_id is not None:
            try:
                self.master.after_cancel(self._autosave_after_id)
            except Exception:
                pass
        self._autosave_after_id = self.master.after(self.autosave_interval * 1000, self._autosave_tick)

    def _autosave_tick(self):
        if self.autosave:
            self.save_game()
        self.schedule_autosave()

    def toggle_autosave(self):
        self.autosave = bool(self.autosave_var.get())
        if self.autosave:
            self.schedule_autosave()
        else:
            if self._autosave_after_id is not None:
                try:
                    self.master.after_cancel(self._autosave_after_id)
                except Exception:
                    pass
                self._autosave_after_id = None
        self.show_notification(f"Autosave {'enabled' if self.autosave else 'disabled'}")

    def apply_settings(self):
        try:
            self.autosave_interval = int(self.interval_var.get())
        except Exception:
            self.autosave_interval = AUTOSAVE_INTERVAL_DEFAULT
        if self.autosave:
            self.schedule_autosave()
        self.show_notification("Settings applied")

    # ---------- helpers ----------
    def show_notification(self, msg, duration=3000):
        self.notification_var.set(msg)
        # clear after duration
        def _clear():
            if self.notification_var.get() == msg:
                self.notification_var.set("")
        self.master.after(duration, _clear)

    def new_game(self):
        self.reset_state()
        self.unlocked_achievements.clear()
        self.update_ui()
        self.update_achievements_ui()
        self.show_game()
        self.show_notification("New game started")

    def on_close(self):
        if self.autosave:
            try:
                self.save_game()
            except Exception:
                pass
        # cancel scheduled callbacks
        if self._autosave_after_id is not None:
            try:
                self.master.after_cancel(self._autosave_after_id)
            except Exception:
                pass
        if self._auto_click_after_id is not None:
            try:
                self.master.after_cancel(self._auto_click_after_id)
            except Exception:
                pass
        self.master.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = ClickerGameApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()