from __future__ import annotations
import tkinter as tk
from tkinter import ttk
from .audio import SoundSystem
from .engine import GameEngine
from .logger import get_logger, setup_logging
from .screens import GameScreen, HelpScreen, LeaderboardScreen, LoginScreen, SettingsScreen, StartScreen
from .storage import Store


class GameApp:

    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("机器学习知识问答闯关系统")
        self.root.geometry("980x720")
        self.root.minsize(900, 640)
        self.storage = Store()
        setup_logging(self.storage.root)
        self.logger = get_logger("app")
        self.logger.info("应用启动，运行目录：%s", self.storage.root)
        self.settings = self.storage.load_settings()
        self.current_user: str | None = None
        self.sound = SoundSystem(self.root, self.settings.sound_enabled)
        self.engine: GameEngine | None = None
        self.container = ttk.Frame(self.root)
        self.container.pack(fill="both", expand=True)
        self.screens = {
            "login": LoginScreen(self.container, self),
            "start": StartScreen(self.container, self),
            "settings": SettingsScreen(self.container, self),
            "help": HelpScreen(self.container, self),
            "leaderboard": LeaderboardScreen(self.container, self),
            "game": GameScreen(self.container, self),
        }
        for screen in self.screens.values():
            screen.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.show("login")

    def login(self, name: str, pwd: str) -> tuple[bool, str]:
        login_ok, status_message = self.storage.login(name, pwd)
        if login_ok:
            self.current_user = self.storage.current_user
            self.settings.player_name = self.current_user or "玩家"
            self.logger.info("登录成功，账号：%s", self.current_user)
        else:
            self.logger.warning("登录失败，输入账号：%s", name.strip())
        return login_ok, status_message

    def start_new_game(self) -> None:
        """用当前用户和设置创建新局。"""
        self.settings.player_name = self.current_user or "玩家"
        self.engine = GameEngine(self.storage, self.settings)
        self.engine.new_game()
        self.logger.info("创建新局并进入游戏：%s", self.settings.player_name)

    def resume_game(self) -> bool:
        """尝试读取当前账号存档并恢复。"""
        self.settings.player_name = self.current_user or "玩家"
        self.engine = GameEngine(self.storage, self.settings)
        loaded_ok = self.engine.load_game()
        if loaded_ok:
            self.logger.info("恢复存档成功：%s", self.settings.player_name)
            return True
        self.engine = None
        self.logger.info("恢复存档失败：%s", self.settings.player_name)
        return False

    def logout(self) -> None:
        self.logger.info("账号退出登录：%s", self.current_user)
        self.current_user = None
        self.engine = None
        self.storage.current_user = None
        self.storage.save_path = self.storage.root / "savegame_guest.json"
        self.show("login")

    def show(self, name: str) -> None:
        screen = self.screens[name]
        screen.tkraise()
        screen.on_show()

    def run(self) -> None:
        self.root.mainloop()

def main() -> None:
    app = GameApp()
    app.run()
