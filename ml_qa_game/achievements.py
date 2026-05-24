from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, List
from .models import PlayerState

@dataclass
class Achievement:
    code: str
    name: str
    description: str
    checker: Callable[[PlayerState], bool]     #接收玩家状态并返回是否满足解锁条件

ACHIEVEMENTS = [
    Achievement("first_blood", "初识模型", "首次答对题目。", lambda s: s.total_correct >= 1),
    Achievement("combo_3", "连续推理", "达成三连击。", lambda s: s.combo >= 3),
    Achievement("score_1000", "千分学者", "总分达到 1000。", lambda s: s.score >= 1000),
    Achievement("score_3000", "模型专家", "总分达到 3000。", lambda s: s.score >= 3000),
    Achievement("accuracy_80", "稳健泛化", "答题准确率达到 80%。", lambda s: s.total_correct + s.total_wrong >= 5 and s.accuracy() >= 0.8),
    Achievement("late_game", "闯关高手", "进入第六关。", lambda s: s.level_index >= 5),
]

class AchievementSystem:
    def evaluate(self, state: PlayerState) -> List[Achievement]:
        unlocked: List[Achievement] = []
        for achievement in ACHIEVEMENTS:
            if achievement.code in state.unlocked_achievements:
                continue
            if achievement.checker(state):     #调用 achievement.checker(state) 检查当前玩家状态是否达标
                state.unlocked_achievements.append(achievement.code)
                unlocked.append(achievement)
        return unlocked
