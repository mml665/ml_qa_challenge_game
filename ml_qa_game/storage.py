from __future__ import annotations
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
from .logger import get_logger, setup_logging
from .models import LeaderboardEntry, PlayerState, Settings

class Store:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or Path(__file__).resolve().parent.parent / "runtime"
        self.root.mkdir(parents=True, exist_ok=True)
        setup_logging(self.root)
        self.logger = get_logger("storage")
        self.current_user: str | None = None
        self.users_path = self.root / "users.json"
        self.save_path = self.root / "savegame_guest.json"
        self.settings_path = self.root / "settings.json"
        self.leaderboard_path = self.root / "leaderboard.json"

    def set_current_user(self, username: str) -> None:
        self.current_user = self.clean_name(username)
        self.save_path = self.root / f"savegame_{self.file_name(self.current_user)}.json"
        self.logger.info("切换当前账号：%s", self.current_user)

    def clean_name(self, username: str) -> str:
        return " ".join((username or "").strip().split())

    def file_name(self, username: str) -> str:
        value = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fff]", "_", username)
        return value or "guest"

    def hash_pwd(self, username: str, password: str) -> str:
        text = f"{self.clean_name(username)}::{password}".encode("utf-8")
        return hashlib.sha256(text).hexdigest()

    def load_users(self) -> Dict[str, Dict[str, str]]:
        data = self.read_json(self.users_path, {})
        if not isinstance(data, dict):
            return {}
        return {str(key): dict(value) for key, value in data.items() if isinstance(value, dict)}

    def save_users(self, users: Dict[str, Dict[str, str]]) -> None:
        self.write_json(self.users_path, users)

    def login(self, username: str, password: str) -> tuple[bool, str]:
        clean_username = self.clean_name(username)
        if not clean_username:
            return False, "请输入用户账号。"
        users = self.load_users()
        if clean_username not in users:
            if password != clean_username:
                self.logger.warning("首次登录失败：账号=%s，默认密码校验不通过", clean_username)
                return False, "新账号首次登录时，默认密码与账号相同。"
            users[clean_username] = {
                "username": clean_username,
                "password_hash": self.hash_pwd(clean_username, password),
            }
            self.save_users(users)
            self.set_current_user(clean_username)
            self.logger.info("创建新账号并登录：%s", clean_username)
            return True, "账号已创建并登录。"
        expected = users[clean_username].get("password_hash", "")
        if expected != self.hash_pwd(clean_username, password):
            self.logger.warning("登录密码错误：账号=%s", clean_username)
            return False, "账号或密码不正确。"
        self.set_current_user(clean_username)
        self.logger.info("账号登录成功：%s", clean_username)
        return True, "登录成功。"

    def change_password(self, username: str, old_password: str, new_password: str) -> tuple[bool, str]:
        username = self.clean_name(username)
        if not username:
            return False, "请先登录账号。"
        if not new_password:
            return False, "新密码不能为空。"
        users = self.load_users()
        if username not in users:
            return False, "账号不存在。"
        if users[username].get("password_hash") != self.hash_pwd(username, old_password):
            self.logger.warning("修改密码失败，原密码不匹配：%s", username)
            return False, "原密码不正确。"
        users[username]["password_hash"] = self.hash_pwd(username, new_password)
        self.save_users(users)
        self.logger.info("密码修改成功：%s", username)
        return True, "密码修改成功。"

    def save_settings(self, settings: Settings) -> None:
        self.write_json(self.settings_path, settings.to_dict())

    def load_settings(self) -> Settings:
        data = self.read_json(self.settings_path, {})
        try:
            return Settings.from_dict(data)
        except Exception:
            return Settings()

    def save_player(self, state: PlayerState) -> None:
        self.write_json(self.save_path, state.to_dict())
        self.logger.info("存档写入完成：%s", self.save_path.name)

    def load_player(self) -> Optional[PlayerState]:
        if not self.save_path.exists():
            self.logger.info("未找到存档文件：%s", self.save_path.name)
            return None
        data = self.read_json(self.save_path, {})
        if not data:
            self.logger.warning("存档文件为空或损坏：%s", self.save_path.name)
            return None
        return PlayerState.from_dict(data)

    def clear_save(self) -> None:
        if self.save_path.exists():
            self.save_path.unlink()

    def load_leaderboard(self) -> List[LeaderboardEntry]:
        data = self.read_json(self.leaderboard_path, [])
        return [LeaderboardEntry.from_dict(item) for item in data]

    def save_leaderboard(self, ranked_entries: List[LeaderboardEntry]) -> None:
        data = [entry.to_dict() for entry in ranked_entries]
        self.write_json(self.leaderboard_path, data)

    def add_leaderboard_entry(self, entry: LeaderboardEntry, limit: int = 20) -> List[LeaderboardEntry]:
        ranked_entries = self.load_leaderboard()
        ranked_entries.append(entry)
        # 排名规则按实际游戏感受设计：先比分数，再比准确率，最后看到达关卡。
        ranked_entries.sort(key=lambda item: (item.score, item.accuracy, item.level_reached), reverse=True)
        kept_entries = ranked_entries[:limit]
        self.save_leaderboard(kept_entries)
        self.logger.info("排行榜已更新，当前条目数：%s", len(kept_entries))
        return kept_entries

    def read_json(self, path: Path, default: Any) -> Any:
        if not path.exists():
            return default
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            self.logger.warning("JSON 解析失败，文件=%s", path)
            return default

    def write_json(self, path: Path, data: Any) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 兼容旧命名。新版代码尽量使用更短、更口语化的 clean_name/file_name/hash_pwd。
    normalize_username = clean_name
    safe_username = file_name
    password_hash = hash_pwd


StorageManager = Store
