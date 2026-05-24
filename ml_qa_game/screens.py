from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from .content import CHARACTERS, LEVELS, MAP_THEMES, get_character, get_map
from .engine import GameEngine
from .logger import get_logger
from .models import Difficulty, GameResult, Settings
from .storage import StorageManager
from .ui import BaseScreen, FONT_SMALL, FONT_SUBTITLE, FONT_TEXT, FONT_TITLE, clear_children, make_button, section_title, wrap_label

class LoginScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.configure(padding=0)
        self.canvas = tk.Canvas(self, highlightthickness=0, bg="#eef4f2")
        self.canvas.pack(fill="both", expand=True)
        self.card = tk.Frame(self.canvas, bg="#ffffff", highlightthickness=1, highlightbackground="#d5e2dc")
        self.card_window = self.canvas.create_window(0, 0, anchor="nw", window=self.card)
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.message_var = tk.StringVar(value="首次登录输入账号，默认密码与账号相同。")
        self.message_label = None
        self.message_box = None
        self.username_entry = None
        self.password_entry = None
        self._build()
        self.canvas.bind("<Configure>", self._layout)

    def _build(self) -> None:
        tk.Label(self.card, text="账号登录", bg="#ffffff", fg="#111d24", font=("Microsoft YaHei", 25, "bold")).pack(anchor="w", padx=34, pady=(34, 8))
        tk.Label(
            self.card,
            text="登录后将使用账号作为玩家名称；存档按账号独立保存，排行榜显示账号成绩。",
            bg="#ffffff",
            fg="#586a64",
            font=("Microsoft YaHei", 11),
            wraplength=420,
            justify="left",
        ).pack(anchor="w", padx=36, pady=(0, 22))
        self.username_entry = self._field("用户账号", self.username_var, False)
        self.password_entry = self._field("登录密码", self.password_var, True)
        tk.Button(
            self.card,
            text="登录 / 首次创建账号",
            command=self.submit,
            bg="#1f6b4a",
            fg="#ffffff",
            activebackground="#18563c",
            activeforeground="#ffffff",
            relief="flat",
            bd=0,
            height=2,
            cursor="hand2",
            font=("Microsoft YaHei", 11, "bold"),
        ).pack(fill="x", padx=36, pady=(16, 10))
        self.message_box = tk.Frame(self.card, bg="#eef6f0", highlightthickness=1, highlightbackground="#d5e2dc")
        self.message_box.pack(fill="x", padx=36, pady=(4, 28))
        self.message_label = tk.Label(
            self.message_box,
            textvariable=self.message_var,
            bg="#eef6f0",
            fg="#4f655e",
            wraplength=398,
            justify="left",
            font=("Microsoft YaHei", 10, "bold"),
            padx=12,
            pady=10,
        )
        self.message_label.pack(fill="x")

    def _field(self, label: str, variable: tk.StringVar, password: bool) -> None:
        tk.Label(self.card, text=label, bg="#ffffff", fg="#263238", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", padx=36, pady=(8, 4))
        entry = tk.Entry(self.card, textvariable=variable, show="*" if password else "", font=("Microsoft YaHei", 12), relief="solid", bd=1)
        entry.pack(fill="x", padx=36, ipady=7)
        entry.bind("<Return>", lambda _event: self.submit())
        return entry

    def _layout(self, event=None) -> None:
        width = max(900, self.canvas.winfo_width())
        height = max(640, self.canvas.winfo_height())
        self.canvas.delete("login_bg")
        self.canvas.create_rectangle(0, 0, width, height, fill="#eef4f2", outline="", tags="login_bg")
        self.canvas.create_oval(-120, -130, 220, 210, fill="#d7e8df", outline="", tags="login_bg")
        self.canvas.create_oval(width - 190, height - 230, width + 130, height + 90, fill="#d9e6ef", outline="", tags="login_bg")
        self.canvas.create_text(48, height - 52, anchor="w", text="机器学习知识问答闯关系统", fill="#78908a", font=("Microsoft YaHei", 10))
        self.canvas.tag_lower("login_bg")
        card_w = 500
        card_h = 420
        self.canvas.coords(self.card_window, (width - card_w) / 2, (height - card_h) / 2)
        self.canvas.itemconfigure(self.card_window, width=card_w, height=card_h)

    def on_show(self) -> None:
        self.password_var.set("")
        self.message_var.set("首次登录输入账号，默认密码与账号相同。")
        if self.message_label:
            self.message_label.configure(fg="#4f655e", bg="#eef6f0")
        if self.message_box:
            self.message_box.configure(bg="#eef6f0", highlightbackground="#d5e2dc")
        if self.password_entry:
            self.password_entry.configure(highlightthickness=0)

    def submit(self) -> None:
        name = self.username_var.get().strip()
        pwd = self.password_var.get()
        login_ok, message = self.app.login(name, pwd)
        self.message_var.set(message)
        if login_ok:
            if self.message_label:
                self.message_label.configure(fg="#1f6b4a", bg="#e8f5ee")
            if self.message_box:
                self.message_box.configure(bg="#e8f5ee", highlightbackground="#8bc6a5")
            self.app.sound.correct()
            self.app.show("start")
        else:
            self.password_var.set("")
            if self.message_label:
                self.message_label.configure(fg="#a72d2d", bg="#fdeeee")
            if self.message_box:
                self.message_box.configure(bg="#fdeeee", highlightbackground="#d98787")
            if self.password_entry:
                self.password_entry.configure(highlightthickness=1, highlightbackground="#b43b3b", highlightcolor="#b43b3b")
                self.password_entry.focus_set()
            self.app.sound.wrong()
            messagebox.showerror("登录失败", message, parent=self)

class StartScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.logger = get_logger("start_screen")
        self.canvas = tk.Canvas(self, highlightthickness=0, bg="#101923")
        self.canvas.pack(fill="both", expand=True)
        self.menu_frame = tk.Frame(self.canvas, bg="#f7fbf7", bd=0, highlightthickness=1, highlightbackground="#d9e7df")
        self.side_frame = tk.Frame(self.canvas, bg="#122331", bd=0, highlightthickness=1, highlightbackground="#24485e")
        self.menu_window = self.canvas.create_window(0, 0, anchor="nw", window=self.menu_frame)
        self.side_window = self.canvas.create_window(0, 0, anchor="nw", window=self.side_frame)
        self.status_text = tk.StringVar()
        self.role_text = tk.StringVar()
        self.map_text = tk.StringVar()
        self.account_text = tk.StringVar()
        self._build_menu()
        self._build_side_panel()
        self.canvas.bind("<Configure>", self._layout)

    def _build_menu(self) -> None:
        tk.Label(
            self.menu_frame,
            text="机器学习知识问答闯关系统",
            bg="#f7fbf7",
            fg="#111d24",
            font=("Microsoft YaHei", 25, "bold"),
        ).pack(anchor="w", padx=28, pady=(28, 8))
        tk.Label(
            self.menu_frame,
            text="选择角色，穿越知识地图，在限时关卡中完成机器学习知识挑战。",
            bg="#f7fbf7",
            fg="#46605a",
            font=("Microsoft YaHei", 11),
            wraplength=460,
            justify="left",
        ).pack(anchor="w", padx=30, pady=(0, 18))
        tk.Label(
            self.menu_frame,
            textvariable=self.account_text,
            bg="#e7f0eb",
            fg="#1f6b4a",
            font=("Microsoft YaHei", 10, "bold"),
            anchor="w",
            padx=12,
            pady=8,
        ).pack(fill="x", padx=28, pady=(0, 14))
        stats = tk.Frame(self.menu_frame, bg="#eef6f0")
        stats.pack(fill="x", padx=28, pady=(0, 18))
        for title, value in [("关卡", "8"), ("题库", "368"), ("角色", "4"), ("地图", "4")]:
            block = tk.Frame(stats, bg="#eef6f0")
            block.pack(side="left", expand=True, fill="x", padx=4, pady=10)
            tk.Label(block, text=value, bg="#eef6f0", fg="#1f6b4a", font=("Microsoft YaHei", 18, "bold")).pack()
            tk.Label(block, text=title, bg="#eef6f0", fg="#5a6d66", font=("Microsoft YaHei", 9)).pack()
        button_area = tk.Frame(self.menu_frame, bg="#f7fbf7")
        button_area.pack(fill="x", padx=28)
        self._menu_button(button_area, "开始新游戏", self.start_new, "#1f6b4a", "#ffffff").pack(fill="x", pady=5)
        self._menu_button(button_area, "继续存档", self.load_game, "#2f6f9f", "#ffffff").pack(fill="x", pady=5)
        grid = tk.Frame(button_area, bg="#f7fbf7")
        grid.pack(fill="x", pady=(6, 0))
        self._menu_button(grid, "游戏设置", lambda: self.app.show("settings"), "#ffffff", "#1d2b32").grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=5)
        self._menu_button(grid, "排行榜", lambda: self.app.show("leaderboard"), "#ffffff", "#1d2b32").grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=5)
        self._menu_button(grid, "帮助说明", lambda: self.app.show("help"), "#ffffff", "#1d2b32").grid(row=1, column=0, sticky="ew", padx=(0, 5), pady=5)
        self._menu_button(grid, "修改密码", self.change_password, "#ffffff", "#1d2b32").grid(row=1, column=1, sticky="ew", padx=(5, 0), pady=5)
        self._menu_button(grid, "退出登录", self.app.logout, "#ffffff", "#8b2f2f").grid(row=2, column=0, sticky="ew", padx=(0, 5), pady=5)
        self._menu_button(grid, "退出游戏", self.app.root.destroy, "#ffffff", "#8b2f2f").grid(row=2, column=1, sticky="ew", padx=(5, 0), pady=5)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        tk.Label(
            self.menu_frame,
            textvariable=self.status_text,
            bg="#f7fbf7",
            fg="#6b7c75",
            font=("Microsoft YaHei", 9),
            wraplength=460,
            justify="left",
        ).pack(anchor="w", padx=30, pady=(18, 24))

    def _build_side_panel(self) -> None:
        tk.Label(self.side_frame, text="当前作战配置", bg="#122331", fg="#d9f2e6", font=("Microsoft YaHei", 17, "bold")).pack(anchor="w", padx=24, pady=(24, 10))
        self._info_card("角色能力", self.role_text)
        self._info_card("地图主题", self.map_text)
        path = tk.Canvas(self.side_frame, width=320, height=160, bg="#122331", highlightthickness=0)
        path.pack(fill="x", padx=18, pady=(8, 12))
        path.create_line(26, 86, 292, 86, fill="#4c7a91", width=6)
        for index in range(8):
            x = 26 + index * 38
            path.create_oval(x - 9, 77, x + 9, 95, fill="#d7a84a" if index == 0 else "#315063", outline="")
            path.create_text(x, 116, text=str(index + 1), fill="#d9f2e6", font=("Microsoft YaHei", 8))
        path.create_oval(5, 36, 47, 78, fill="#1f6b4a", outline="#d7a84a", width=3)
        path.create_text(26, 57, text="AI", fill="#ffffff", font=("Microsoft YaHei", 10, "bold"))
        tk.Label(
            self.side_frame,
            text="提示：答题正确会获得基础分、连击分、时间分、难度分和角色加成。",
            bg="#122331",
            fg="#a9c8c0",
            wraplength=300,
            justify="left",
            font=("Microsoft YaHei", 10),
        ).pack(anchor="w", padx=24, pady=(4, 20))

    def _info_card(self, title: str, variable: tk.StringVar) -> None:
        card = tk.Frame(self.side_frame, bg="#193140", highlightthickness=1, highlightbackground="#2d566d")
        card.pack(fill="x", padx=22, pady=8)
        tk.Label(card, text=title, bg="#193140", fg="#d7a84a", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", padx=14, pady=(12, 4))
        tk.Label(card, textvariable=variable, bg="#193140", fg="#edf7f3", wraplength=285, justify="left", font=("Microsoft YaHei", 10)).pack(anchor="w", padx=14, pady=(0, 14))

    def _menu_button(self, parent, text: str, command, bg: str, fg: str) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground="#dfeee6",
            activeforeground="#111d24",
            relief="flat",
            bd=0,
            height=2,
            cursor="hand2",
            font=("Microsoft YaHei", 11, "bold"),
        )

    def on_show(self) -> None:
        character = get_character(self.app.settings.selected_character)
        theme = get_map(self.app.settings.selected_map)
        account = self.app.current_user or "未登录"
        self.account_text.set(f"当前账号：{account}")
        self.role_text.set(f"{character.name}\n{character.description}\n{character.describe_bonus()}")
        self.map_text.set(f"{theme.name}\n{theme.description}")
        save_state = self.app.storage.load_player()
        if save_state:
            self.status_text.set(f"检测到本地存档：{save_state.player_name}，第 {save_state.level_index + 1} 关，分数 {save_state.score}。")
        else:
            self.status_text.set("暂无本地存档。建议先进入游戏设置选择角色、地图和难度。")
        self._draw_background()

    def change_password(self) -> None:
        name = self.app.current_user
        if not name:
            messagebox.showwarning("提示", "请先登录账号。")
            self.app.show("login")
            return
        old_pwd = simpledialog.askstring("修改密码", "请输入原密码：", show="*", parent=self)
        if old_pwd is None:
            return
        new_pwd = simpledialog.askstring("修改密码", "请输入新密码：", show="*", parent=self)
        if new_pwd is None:
            return
        confirm = simpledialog.askstring("修改密码", "请再次输入新密码：", show="*", parent=self)
        if confirm is None:
            return
        if new_pwd != confirm:
            self.app.sound.wrong()
            messagebox.showerror("修改失败", "两次输入的新密码不一致。")
            return
        ok, message = self.app.storage.change_password(name, old_pwd, new_pwd)
        if ok:
            self.app.sound.correct()
            messagebox.showinfo("修改成功", message)
        else:
            self.app.sound.wrong()
            messagebox.showerror("修改失败", message)

    def _layout(self, event=None) -> None:
        width = max(900, self.canvas.winfo_width())
        height = max(640, self.canvas.winfo_height())
        menu_w = min(540, int(width * 0.56))
        side_w = min(360, width - menu_w - 72)
        left = max(28, int((width - menu_w - side_w - 28) / 2))
        top = max(24, int((height - 580) / 2))
        self.canvas.coords(self.menu_window, left, top)
        self.canvas.itemconfigure(self.menu_window, width=menu_w, height=580)
        self.canvas.coords(self.side_window, left + menu_w + 28, top)
        self.canvas.itemconfigure(self.side_window, width=side_w, height=580)
        self._draw_background()

    def _draw_background(self) -> None:
        self.canvas.delete("bg")
        width = max(900, self.canvas.winfo_width())
        height = max(640, self.canvas.winfo_height())
        theme = get_map(self.app.settings.selected_map)
        self.canvas.create_rectangle(0, 0, width, height, fill="#eef4f2", outline="", tags="bg")
        self.canvas.create_rectangle(0, 0, width, 118, fill="#dfeae6", outline="", tags="bg")
        self.canvas.create_rectangle(0, height - 92, width, height, fill="#e7efeb", outline="", tags="bg")
        self.canvas.create_oval(-120, -140, 220, 200, fill="#d3e4dd", outline="", tags="bg")
        self.canvas.create_oval(width - 180, height - 220, width + 130, height + 90, fill="#d7e4ee", outline="", tags="bg")
        self.canvas.create_line(0, 118, width, 118, fill="#cadbd4", width=1, tags="bg")
        self.canvas.create_line(0, height - 92, width, height - 92, fill="#d0ded8", width=1, tags="bg")
        for i in range(9):
            x = 80 + i * 105
            y = 70 if i % 2 == 0 else height - 58
            self.canvas.create_oval(x, y, x + 6, y + 6, fill=theme.accent, outline="", tags="bg")
        self.canvas.tag_lower("bg")

    def start_new(self) -> None:
        self.app.sound.click()
        self.app.start_new_game()
        self.logger.info("从开始界面启动新局：账号=%s", self.app.current_user)
        self.app.show("game")

    def load_game(self) -> None:
        self.app.sound.click()
        if self.app.resume_game():
            self.logger.info("从开始界面进入存档：账号=%s", self.app.current_user)
            self.app.show("game")
        else:
            messagebox.showinfo("提示", "暂无本地存档，请开始新游戏。")

class SettingsScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.configure(padding=24)
        self.difficulty_var = tk.StringVar()
        self.sound_var = tk.BooleanVar()
        self.auto_save_var = tk.BooleanVar()
        self.character_var = tk.StringVar()
        self.map_var = tk.StringVar()
        self.count_var = tk.IntVar()

        ttk.Label(self, text="游戏设置", font=FONT_TITLE).pack(anchor="w")
        ttk.Label(self, text="玩家名称由登录账号决定，账号和密码请在开始界面管理。", font=FONT_TEXT).pack(anchor="w", pady=(8, 0))
        form = ttk.Frame(self)
        form.pack(fill="x", pady=16)
        difficulty = ttk.Combobox(form, textvariable=self.difficulty_var, state="readonly", values=[item.value for item in Difficulty], width=25)
        self._row(form, "难度", difficulty, 0)
        character = ttk.Combobox(form, textvariable=self.character_var, state="readonly", values=[c.code for c in CHARACTERS], width=25)
        self._row(form, "角色", character, 1)
        theme = ttk.Combobox(form, textvariable=self.map_var, state="readonly", values=[m.code for m in MAP_THEMES], width=25)
        self._row(form, "地图", theme, 2)
        self._row(form, "每关题数", ttk.Spinbox(form, from_=5, to=10, textvariable=self.count_var, width=26), 3)
        self._row(form, "音效", ttk.Checkbutton(form, variable=self.sound_var, text="开启音效"), 4)
        self._row(form, "自动存档", ttk.Checkbutton(form, variable=self.auto_save_var, text="开启自动存档"), 5)

        self.info = ttk.Label(self, text="", wraplength=760, justify="left", font=FONT_TEXT)
        self.info.pack(fill="x", pady=10)
        buttons = ttk.Frame(self)
        buttons.pack(anchor="w", pady=12)
        make_button(buttons, "保存设置", self.save).pack(side="left", padx=5)
        make_button(buttons, "返回开始", lambda: app.show("start")).pack(side="left", padx=5)

    def on_show(self) -> None:
        active_settings = self.app.settings
        self.difficulty_var.set(active_settings.difficulty.value)
        self.sound_var.set(active_settings.sound_enabled)
        self.auto_save_var.set(active_settings.auto_save)
        self.character_var.set(active_settings.selected_character)
        self.map_var.set(active_settings.selected_map)
        self.count_var.set(active_settings.question_count_per_level)
        self.refresh_info()

    def _row(self, form, label, widget, row) -> None:
        ttk.Label(form, text=label, font=FONT_TEXT).grid(row=row, column=0, sticky="w", padx=6, pady=6)
        widget.grid(row=row, column=1, sticky="w", padx=6, pady=6)

    def refresh_info(self) -> None:
        character = get_character(self.character_var.get() or "analyst")
        theme = get_map(self.map_var.get() or "campus")
        self.info.config(text=f"角色：{character.name}，{character.describe_bonus()}。地图：{theme.name}，{theme.description}")

    def save(self) -> None:
        self.app.settings = Settings(
            player_name=self.app.current_user or self.app.settings.player_name or "玩家",
            difficulty=Difficulty(self.difficulty_var.get()),
            sound_enabled=self.sound_var.get(),
            selected_character=self.character_var.get(),
            selected_map=self.map_var.get(),
            auto_save=self.auto_save_var.get(),
            question_count_per_level=int(self.count_var.get()),
        )
        self.app.storage.save_settings(self.app.settings)
        self.app.sound.set_enabled(self.app.settings.sound_enabled)
        self.app.sound.correct()
        messagebox.showinfo("设置已保存", "游戏设置已保存到本地。")

class HelpScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.configure(padding=24)
        ttk.Label(self, text="帮助说明", font=FONT_TITLE).pack(anchor="w")
        wrap_label(self, "目标：在限定时间和生命值内连续通过八个机器学习知识关卡。")
        wrap_label(self, "答题：每题四个选项，回答正确获得基础分、连击分、时间分、难度分和角色加成。")
        wrap_label(self, "失败：时间耗尽、生命值耗尽、或本关错误次数超过限制都会失败。")
        wrap_label(self, "存档：开启自动存档后，游戏会在每次答题后保存进度。")
        wrap_label(self, "角色：数据分析师偏得分，算法工程师偏时间，模型守护者拥有护盾，研究员连击收益高。")
        wrap_label(self, "暂停：游戏中可随时暂停，暂停期间倒计时停止。")
        make_button(self, "返回开始", lambda: app.show("start")).pack(anchor="w", pady=16)

class LeaderboardScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.configure(padding=24)
        ttk.Label(self, text="排行榜", font=FONT_TITLE).pack(anchor="w")
        self.table = ttk.Treeview(self, columns=("name", "score", "level", "accuracy", "time"), show="headings", height=14)
        for key, text, width in [
            ("name", "用户账号", 150), ("score", "分数", 100), ("level", "关卡", 80), ("accuracy", "准确率", 100), ("time", "时间", 180)
        ]:
            self.table.heading(key, text=text)
            self.table.column(key, width=width, anchor="center")
        self.table.pack(fill="both", expand=True, pady=12)
        make_button(self, "返回开始", lambda: app.show("start")).pack(anchor="w")

    def on_show(self) -> None:
        for item in self.table.get_children():
            self.table.delete(item)
        for entry in self.app.storage.load_leaderboard():
            self.table.insert("", "end", values=(entry.player_name, entry.score, entry.level_reached, f"{entry.accuracy:.0%}", entry.created_at))

class GameScreen(BaseScreen):
    def __init__(self, master, app) -> None:
        super().__init__(master, app)
        self.configure(padding=14)
        self.after_id = None
        self.header = ttk.Label(self, text="", font=FONT_SUBTITLE)
        self.header.pack(anchor="w")
        self.canvas = tk.Canvas(self, height=320, highlightthickness=0)
        self.canvas.pack(fill="x", pady=8)
        self.question_label = ttk.Label(self, text="", wraplength=860, justify="left", font=FONT_SUBTITLE)
        self.question_label.pack(fill="x", pady=8)
        self.option_frame = ttk.Frame(self)
        self.option_frame.pack(fill="x")
        self.feedback = tk.Text(self, height=6, wrap="word", font=FONT_TEXT)
        self.feedback.pack(fill="both", expand=False, pady=8)
        self.feedback.configure(state="disabled")
        control = ttk.Frame(self)
        control.pack(fill="x")
        make_button(control, "暂停/继续", self.toggle_pause, 12).pack(side="left", padx=4)
        make_button(control, "保存进度", self.save, 12).pack(side="left", padx=4)
        make_button(control, "返回开始", self.back_to_start, 12).pack(side="left", padx=4)

    def on_show(self) -> None:
        self.refresh()
        self.schedule_tick()

    def schedule_tick(self) -> None:
        if self.after_id:
            self.after_cancel(self.after_id)
        self.after_id = self.after(1000, self.tick)

    def tick(self) -> None:
        engine = self.app.engine
        if engine:
            engine.tick()
            self.refresh()
            if engine.result == GameResult.RUNNING:
                self.schedule_tick()

    def refresh(self) -> None:
        engine = self.app.engine
        if engine is None:
            return
        level = engine.current_level()
        state = engine.state
        self.header.config(text=f"第 {level.level_id} 关 {level.name} ｜ 分数 {state.score} ｜ 生命 {state.lives} ｜ 连击 {state.combo} ｜ 时间 {engine.remaining_time}s")
        self.draw_map()
        question = engine.current_question()
        if question:
            self.question_label.config(text=f"{question.title}")
            clear_children(self.option_frame)
            for index, option in enumerate(question.options):
                btn = ttk.Button(self.option_frame, text=f"{chr(65 + index)}. {option}", command=lambda i=index: self.answer(i))
                btn.pack(fill="x", pady=3)
        self.set_feedback(engine.last_feedback)
        if engine.result == GameResult.VICTORY:
            self.app.sound.victory()
            messagebox.showinfo("胜利", "恭喜通关！成绩已写入排行榜。")
            self.app.show("leaderboard")
        elif engine.result == GameResult.DEFEAT:
            self.app.sound.defeat()
            messagebox.showinfo("闯关失败", "本局结束，成绩已写入排行榜。")
            self.app.show("leaderboard")

    def draw_map(self) -> None:
        engine = self.app.engine
        if engine is None:
            return
        theme = get_map(self.app.settings.selected_map)
        character = get_character(self.app.settings.selected_character)
        self.canvas.configure(bg=theme.background)
        self.canvas.delete("all")
        width = max(860, self.canvas.winfo_width())
        height = 320
        y = 202
        self.canvas.create_rectangle(0, 0, width, height, fill=theme.background, outline="")
        self.canvas.create_rectangle(0, 0, width, 52, fill="#ffffff", outline="")
        self.canvas.create_text(22, 26, anchor="w", text=f"{theme.name} ｜ {theme.description}", fill="#263238", font=("Microsoft YaHei", 11, "bold"))
        self.canvas.create_rectangle(16, 64, width - 16, 304, fill="#ffffff", outline="#d7e2dc")
        self.draw_map_scene(theme, width, height)
        points = []
        step = (width - 110) / max(1, len(LEVELS) - 1)
        for index in range(len(LEVELS)):
            x = 55 + index * step
            offset = -34 if index % 2 == 0 else 24
            points.append((x, y + offset))
        for index in range(len(points) - 1):
            x1, y1 = points[index]
            x2, y2 = points[index + 1]
            color = theme.path_color if index < engine.state.level_index else "#c4d0cc"
            self.canvas.create_line(x1, y1, x2, y2, fill="#ffffff", width=16, capstyle="round")
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=8, capstyle="round")
        for index, level in enumerate(LEVELS):
            x, node_y = points[index]
            color = theme.node_color if index <= engine.state.level_index else "#b8c0c2"
            outline = theme.accent if index == engine.state.level_index else "#ffffff"
            self.canvas.create_oval(x - 19, node_y - 19, x + 19, node_y + 19, fill=color, outline=outline, width=3)
            self.canvas.create_text(x, node_y, text=str(level.level_id), fill="#ffffff", font=("Microsoft YaHei", 10, "bold"))
            self.canvas.create_text(x, node_y + 34, text=level.name[:4], fill="#263238", font=FONT_SMALL)
        player_x, player_y = points[engine.state.level_index]
        self.canvas.create_oval(player_x - 27, player_y - 72, player_x + 27, player_y - 18, fill=character.color, outline=theme.accent, width=3)
        self.canvas.create_text(player_x, player_y - 45, text=character.name[:2], fill="white", font=("Microsoft YaHei", 10, "bold"))
        self.canvas.create_line(player_x, player_y - 18, player_x, player_y - 2, fill=theme.accent, width=2)

    def draw_map_scene(self, theme, width: int, height: int) -> None:
        code = theme.code
        if code == "campus":
            self.canvas.create_rectangle(16, 210, width - 16, 304, fill="#dcefe4", outline="")
            self.canvas.create_oval(width * 0.50 - 58, 88, width * 0.50 + 58, 154, fill="#cfe4ee", outline="#9dbdca")
            self.canvas.create_text(width * 0.50, 122, text="数据湖", fill="#3e6675", font=FONT_SMALL)
            self.draw_building(58, 100, 176, 172, "知识学院", "#e8f0ed", "#b7c9c1")
            self.draw_building(width - 196, 90, width - 76, 184, "模型图书馆", "#e2f1eb", "#a9c5b9")
            for x, y in [(230, 108), (272, 152), (width - 270, 130), (width - 236, 178), (width * 0.33, 232), (width * 0.68, 232)]:
                self.draw_tree(x, y, "#7fb08a")
        elif code == "lab":
            self.canvas.create_rectangle(16, 64, width - 16, 304, fill="#eef5ec", outline="")
            for x in [86, 250, width - 330, width - 170]:
                self.canvas.create_rectangle(x, 106, x + 118, 158, fill="#dfeadb", outline="#9fb796")
                self.canvas.create_rectangle(x + 14, 122, x + 104, 132, fill="#6fa36d", outline="")
                self.canvas.create_text(x + 59, 145, text="实验台", fill="#435b3e", font=FONT_SMALL)
            self.canvas.create_rectangle(width * 0.44, 76, width * 0.56, 132, fill="#e7f0e5", outline="#9fb796")
            self.canvas.create_text(width * 0.50, 105, text="验证舱", fill="#435b3e", font=FONT_SMALL)
            for x in [130, 420, width - 250]:
                self.canvas.create_line(x, 70, x, 288, fill="#c9d8c4", width=2)
                self.canvas.create_line(x - 28, 96, x + 28, 96, fill="#c9d8c4", width=2)
        elif code == "cloud":
            self.canvas.create_rectangle(16, 64, width - 16, 304, fill="#f0edf6", outline="")
            for x, y, label in [(112, 122, "云节点"), (width * 0.36, 92, "特征服务"), (width * 0.62, 126, "训练集群"), (width - 136, 96, "GPU 城")]:
                self.draw_cloud(x, y, label)
            self.canvas.create_rectangle(width * 0.42, 210, width * 0.58, 266, fill="#ded3eb", outline="#b8a4cf")
            self.canvas.create_text(width * 0.50, 238, text="云端平台", fill="#5b4370", font=FONT_SMALL)
            for x in [width * 0.28, width * 0.50, width * 0.72]:
                self.canvas.create_line(x, 138, x, 212, fill="#cab9dc", width=3, dash=(4, 4))
        else:
            self.canvas.create_rectangle(16, 64, width - 16, 304, fill="#f4eee3", outline="")
            self.draw_factory(62, 100, 190, 172, "特征工坊")
            self.draw_factory(width - 214, 92, width - 78, 178, "部署站")
            self.canvas.create_rectangle(width * 0.38, 82, width * 0.58, 148, fill="#efe0c8", outline="#c7a96c")
            self.canvas.create_text(width * 0.48, 114, text="监控中心", fill="#6e5630", font=FONT_SMALL)
            self.canvas.create_line(62, 262, width - 78, 262, fill="#c7a96c", width=8)
            for x in range(100, int(width - 100), 80):
                self.canvas.create_oval(x - 12, 250, x + 12, 274, fill="#d6bd88", outline="")

    def draw_building(self, x1, y1, x2, y2, label: str, fill: str, outline: str) -> None:
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline)
        self.canvas.create_polygon(x1 - 8, y1, x2 + 8, y1, (x1 + x2) / 2, y1 - 34, fill="#cdded6", outline=outline)
        for x in range(int(x1 + 18), int(x2 - 10), 30):
            self.canvas.create_rectangle(x, y1 + 22, x + 14, y1 + 40, fill="#ffffff", outline=outline)
        self.canvas.create_text((x1 + x2) / 2, y2 - 18, text=label, fill="#47655b", font=FONT_SMALL)

    def draw_tree(self, x, y, color: str) -> None:
        self.canvas.create_rectangle(x - 4, y + 14, x + 4, y + 34, fill="#8b6b45", outline="")
        self.canvas.create_oval(x - 18, y - 4, x + 18, y + 30, fill=color, outline="")

    def draw_cloud(self, x, y, label: str) -> None:
        self.canvas.create_oval(x - 44, y - 14, x + 6, y + 26, fill="#ebe4f2", outline="#c8b0d7")
        self.canvas.create_oval(x - 10, y - 30, x + 42, y + 22, fill="#ebe4f2", outline="#c8b0d7")
        self.canvas.create_oval(x + 18, y - 10, x + 60, y + 26, fill="#ebe4f2", outline="#c8b0d7")
        self.canvas.create_text(x + 8, y + 2, text=label, fill="#5b4370", font=FONT_SMALL)

    def draw_factory(self, x1, y1, x2, y2, label: str) -> None:
        self.canvas.create_rectangle(x1, y1, x2, y2, fill="#f1e3cd", outline="#c7a96c")
        self.canvas.create_polygon(x1, y1, x1 + 38, y1 - 24, x1 + 76, y1, x2, y1 - 22, x2, y1, fill="#dfc18b", outline="#c7a96c")
        self.canvas.create_rectangle(x1 + 16, y1 - 40, x1 + 34, y1, fill="#d3b483", outline="#c7a96c")
        self.canvas.create_text((x1 + x2) / 2, y2 - 20, text=label, fill="#6e5630", font=FONT_SMALL)

    def answer(self, index: int) -> None:
        engine = self.app.engine
        if engine is None:
            return
        if engine.result == GameResult.PAUSED:
            messagebox.showinfo("暂停中", "请先继续游戏再答题。")
            return
        correct = engine.answer(index)
        if correct:
            self.app.sound.correct()
        else:
            self.app.sound.wrong()
        self.refresh()

    def toggle_pause(self) -> None:
        engine = self.app.engine
        if engine is None:
            return
        if engine.result == GameResult.PAUSED:
            engine.resume()
        elif engine.result == GameResult.RUNNING:
            engine.pause()
        self.refresh()
        if engine.result == GameResult.RUNNING:
            self.schedule_tick()

    def save(self) -> None:
        if self.app.engine:
            self.app.storage.save_player(self.app.engine.state)
            self.app.sound.correct()
            messagebox.showinfo("存档", "当前进度已保存。")

    def back_to_start(self) -> None:
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.app.show("start")

    def set_feedback(self, text: str) -> None:
        self.feedback.configure(state="normal")
        self.feedback.delete("1.0", "end")
        self.feedback.insert("1.0", text)
        self.feedback.configure(state="disabled")
