from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import uuid4


class Difficulty(str, Enum):
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"


class QuestionType(str, Enum):
    SINGLE = "single"
    TRUE_FALSE = "true_false"


class GameResult(str, Enum):
    RUNNING = "running"
    VICTORY = "victory"
    DEFEAT = "defeat"
    PAUSED = "paused"

@dataclass
class Question:
    question_id: str
    topic: str
    title: str
    options: List[str]
    answer_index: int
    explanation: str
    difficulty: Difficulty = Difficulty.NORMAL
    question_type: QuestionType = QuestionType.SINGLE
    level_hint: int = 1

    def is_correct(self, index: int) -> bool:
        return index == self.answer_index

    def correct_answer(self) -> str:
        if 0 <= self.answer_index < len(self.options):
            return self.options[self.answer_index]
        return ""

    def to_dict(self) -> Dict[str, object]:
        return {
            "question_id": self.question_id,
            "topic": self.topic,
            "title": self.title,
            "options": list(self.options),
            "answer_index": self.answer_index,
            "explanation": self.explanation,
            "difficulty": self.difficulty.value,
            "question_type": self.question_type.value,
            "level_hint": self.level_hint,
        }

@dataclass
class LevelConfig:
    level_id: int
    name: str
    topic: str
    required_correct: int
    time_limit: int
    mistake_limit: int
    score_multiplier: float
    map_theme: str
    intro: str

    def to_dict(self) -> Dict[str, object]:
        return {
            "level_id": self.level_id,
            "name": self.name,
            "topic": self.topic,
            "required_correct": self.required_correct,
            "time_limit": self.time_limit,
            "mistake_limit": self.mistake_limit,
            "score_multiplier": self.score_multiplier,
            "map_theme": self.map_theme,
            "intro": self.intro,
        }

@dataclass
class Character:
    code: str
    name: str
    description: str
    color: str
    bonus_type: str
    bonus_value: float

    def describe_bonus(self) -> str:
        if self.bonus_type == "time":
            return f"每关额外 {int(self.bonus_value)} 秒"
        if self.bonus_type == "score":
            return f"得分加成 {int(self.bonus_value * 100)}%"
        if self.bonus_type == "shield":
            return "每关可抵消一次错误"
        return "均衡型角色"

@dataclass
class MapTheme:
    code: str
    name: str
    description: str
    background: str
    path_color: str
    node_color: str
    accent: str

@dataclass
class Settings:
    player_name: str = "玩家"
    difficulty: Difficulty = Difficulty.NORMAL
    sound_enabled: bool = True
    selected_character: str = "analyst"
    selected_map: str = "campus"
    auto_save: bool = True
    question_count_per_level: int = 5

    def to_dict(self) -> Dict[str, object]:
        return {
            "player_name": self.player_name,
            "difficulty": self.difficulty.value,
            "sound_enabled": self.sound_enabled,
            "selected_character": self.selected_character,
            "selected_map": self.selected_map,
            "auto_save": self.auto_save,
            "question_count_per_level": self.question_count_per_level,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Settings":
        return cls(
            player_name=str(data.get("player_name", "玩家")),
            difficulty=Difficulty(str(data.get("difficulty", Difficulty.NORMAL.value))),
            sound_enabled=bool(data.get("sound_enabled", True)),
            selected_character=str(data.get("selected_character", "analyst")),
            selected_map=str(data.get("selected_map", "campus")),
            auto_save=bool(data.get("auto_save", True)),
            question_count_per_level=int(data.get("question_count_per_level", 5)),
        )

@dataclass
class PlayerState:
    player_id: str = field(default_factory=lambda: uuid4().hex)
    player_name: str = "玩家"
    level_index: int = 0
    score: int = 0
    total_correct: int = 0
    total_wrong: int = 0
    lives: int = 3
    combo: int = 0
    shield_available: bool = False
    answered_questions: List[str] = field(default_factory=list)
    unlocked_achievements: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    updated_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def accuracy(self) -> float:
        total = self.total_correct + self.total_wrong
        if total == 0:
            return 0.0
        return self.total_correct / total

    def to_dict(self) -> Dict[str, object]:
        return {
            "player_id": self.player_id,
            "player_name": self.player_name,
            "level_index": self.level_index,
            "score": self.score,
            "total_correct": self.total_correct,
            "total_wrong": self.total_wrong,
            "lives": self.lives,
            "combo": self.combo,
            "shield_available": self.shield_available,
            "answered_questions": list(self.answered_questions),
            "unlocked_achievements": list(self.unlocked_achievements),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "PlayerState":
        return cls(
            player_id=str(data.get("player_id", uuid4().hex)),
            player_name=str(data.get("player_name", "玩家")),
            level_index=int(data.get("level_index", 0)),
            score=int(data.get("score", 0)),
            total_correct=int(data.get("total_correct", 0)),
            total_wrong=int(data.get("total_wrong", 0)),
            lives=int(data.get("lives", 3)),
            combo=int(data.get("combo", 0)),
            shield_available=bool(data.get("shield_available", False)),
            answered_questions=list(data.get("answered_questions", [])),
            unlocked_achievements=list(data.get("unlocked_achievements", [])),
            created_at=str(data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
            updated_at=str(data.get("updated_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
        )

@dataclass
class LeaderboardEntry:
    player_name: str
    score: int
    level_reached: int
    accuracy: float
    character: str
    map_theme: str
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    def to_dict(self) -> Dict[str, object]:
        return {
            "player_name": self.player_name,
            "score": self.score,
            "level_reached": self.level_reached,
            "accuracy": round(self.accuracy, 4),
            "character": self.character,
            "map_theme": self.map_theme,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "LeaderboardEntry":
        return cls(
            player_name=str(data.get("player_name", "玩家")),
            score=int(data.get("score", 0)),
            level_reached=int(data.get("level_reached", 1)),
            accuracy=float(data.get("accuracy", 0.0)),
            character=str(data.get("character", "analyst")),
            map_theme=str(data.get("map_theme", "campus")),
            created_at=str(data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))),
        )
