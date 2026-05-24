from __future__ import annotations
from dataclasses import dataclass
from .models import Difficulty, LevelConfig

@dataclass
class ScoreLine:
    base: int
    combo_bonus: int
    time_bonus: int
    difficulty_bonus: int
    character_bonus: int

    @property
    def total(self) -> int:
        return self.base + self.combo_bonus + self.time_bonus + self.difficulty_bonus + self.character_bonus

    def explain(self) -> str:
        return (
            f"基础{self.base} + 连击{self.combo_bonus} + 时间{self.time_bonus} "
            f"+ 难度{self.difficulty_bonus} + 角色{self.character_bonus} = {self.total}"
        )

class Scorer:
    def __init__(self, difficulty: Difficulty) -> None:
        self.difficulty = difficulty

    def score_right(self, level: LevelConfig, combo: int, time_left: int, role_bonus: float) -> ScoreLine:
        base = int(100 * level.score_multiplier)
        combo_bonus = min(160, max(0, combo - 1) * 20)
        time_bonus = min(120, max(0, time_left) // 5)
        difficulty_bonus = self.difficulty_bonus(base)
        character_value = int((base + combo_bonus) * role_bonus)
        return ScoreLine(base, combo_bonus, time_bonus, difficulty_bonus, character_value)

    def penalty(self, level: LevelConfig) -> int:
        if self.difficulty == Difficulty.EASY:
            return int(25 * level.score_multiplier)
        if self.difficulty == Difficulty.HARD:
            return int(60 * level.score_multiplier)
        return int(40 * level.score_multiplier)

    def lives(self) -> int:
        return 5

    def time_rate(self) -> float:
        return 1.2

    def difficulty_bonus(self, base: int) -> int:
        if self.difficulty == Difficulty.EASY:
            return 0
        if self.difficulty == Difficulty.HARD:
            return int(base * 0.35)
        return int(base * 0.15)


    correct_answer_score = score_right
    wrong_answer_penalty = penalty
    starting_lives = lives
    time_factor = time_rate


ScoreBreakdown = ScoreLine
ScoreSystem = Scorer
