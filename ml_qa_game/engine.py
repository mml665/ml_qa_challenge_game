from __future__ import annotations
import random
from datetime import datetime
from typing import List, Optional
from .achievements import AchievementSystem
from .content import LEVELS, get_character, level_by_index
from .logger import get_logger
from .models import GameResult, LeaderboardEntry, PlayerState, Question, Settings
from .question_bank import QUESTION_BANK
from .scoring import Scorer
from .storage import Store


class GameEngine:

    def __init__(self, store: Store, settings: Settings) -> None:
        self.storage = store
        self.settings = settings
        self.logger = get_logger("engine")
        self.scorer = Scorer(settings.difficulty)
        self.achievements = AchievementSystem()
        self.state = PlayerState(player_name=settings.player_name)
        self.current_questions: List[Question] = []
        self.current_question_index = 0
        self.correct_in_level = 0
        self.wrong_in_level = 0
        self.remaining_time = 0
        self.result = GameResult.RUNNING
        self.last_feedback = "准备开始机器学习知识闯关。"
        self.level_completed_message = ""

    def new_game(self) -> None:
        self.state = PlayerState(player_name=self.settings.player_name)
        self.state.lives = self.scorer.lives()
        role = get_character(self.settings.selected_character)
        self.state.shield_available = role.bonus_type == "shield"
        self.result = GameResult.RUNNING
        self.prepare_level(0)
        self.autosave()
        self.logger.info("开始新游戏：玩家=%s，难度=%s", self.state.player_name, self.settings.difficulty.value)

    def load_game(self) -> bool:
        saved_state = self.storage.load_player()
        if saved_state is None:
            self.logger.info("读取存档失败：没有可用存档")
            return False
        self.state = saved_state
        self.prepare_level(self.state.level_index)
        self.result = GameResult.RUNNING
        self.logger.info("读取存档成功：玩家=%s，关卡=%s", self.state.player_name, self.state.level_index + 1)
        return True

    def prepare_level(self, level_no: int) -> None:
        self.state.level_index = max(0, min(level_no, len(LEVELS) - 1))
        level = self.current_level()
        role = get_character(self.settings.selected_character)
        bonus_time = int(role.bonus_value) if role.bonus_type == "time" else 0
        self.remaining_time = int(level.time_limit * self.scorer.time_rate()) + bonus_time
        self.correct_in_level = 0
        self.wrong_in_level = 0
        self.current_question_index = 0
        if role.bonus_type == "shield":
            self.state.shield_available = True
        self.current_questions = self.select_questions(level.topic, level.level_id)
        self.last_feedback = f"进入第 {level.level_id} 关：{level.name}。{level.intro}"
        self.level_completed_message = ""
        self.logger.info("进入关卡：%s - %s", level.level_id, level.name)

    def current_level(self):
        return level_by_index(self.state.level_index)

    def current_question(self) -> Optional[Question]:
        if not self.current_questions:
            return None
        if self.current_question_index >= len(self.current_questions):
            self.current_question_index = len(self.current_questions) - 1
        return self.current_questions[self.current_question_index]

    def answer(self, choice: int) -> bool:
        #处理一次作答和推动后面的状态轮转。
        if self.result != GameResult.RUNNING:
            return False
        current = self.current_question()
        if current is None:
            self.result = GameResult.DEFEAT
            self.logger.warning("作答失败：当前没有可用题目")
            return False
        is_correct = current.is_correct(choice)
        self.mark_question_as_answered(current)
        if is_correct:
            self.handle_correct(current)
        else:
            self.handle_wrong(current)
        # 避免两个分支各自处理自己的存档、成就和关卡。
        self.after_answer()
        return is_correct

    def mark_question_as_answered(self, question: Question) -> None:
        if question.question_id not in self.state.answered_questions:
            self.state.answered_questions.append(question.question_id)

    def after_answer(self) -> None:
        self.state.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        newly_unlocked = self.achievements.evaluate(self.state)
        if newly_unlocked:
            names = "、".join(item.name for item in newly_unlocked)
            self.logger.info("解锁成就：%s", names)
        self.advance_or_finish()
        self.autosave()

    def pause(self) -> None:
        if self.result == GameResult.RUNNING:
            self.result = GameResult.PAUSED
            self.last_feedback = "游戏已暂停。"
            self.logger.info("游戏暂停")

    def resume(self) -> None:
        if self.result == GameResult.PAUSED:
            self.result = GameResult.RUNNING
            self.last_feedback = "游戏继续，保持专注。"
            self.logger.info("游戏继续")

    def tick(self) -> None:
        if self.result != GameResult.RUNNING:
            return
        self.remaining_time -= 1
        if self.remaining_time <= 0:
            self.result = GameResult.DEFEAT
            self.last_feedback = "时间耗尽，闯关失败。"
            self.finish_to_leaderboard()
            self.logger.info("时间耗尽，游戏失败")

    def finish_to_leaderboard(self) -> None:
        entry = LeaderboardEntry(
            player_name=self.state.player_name,
            score=self.state.score,
            level_reached=self.state.level_index + 1,
            accuracy=self.state.accuracy(),
            character=self.settings.selected_character,
            map_theme=self.settings.selected_map,
        )
        self.storage.add_leaderboard_entry(entry)
        self.logger.info("成绩写入排行榜：玩家=%s，分数=%s", entry.player_name, entry.score)

    def autosave(self) -> None:
        if self.settings.auto_save and self.result in {GameResult.RUNNING, GameResult.PAUSED}:
            self.storage.save_player(self.state)

    def handle_correct(self, question: Question) -> None:
        level = self.current_level()
        role = get_character(self.settings.selected_character)
        bonus = role.bonus_value if role.bonus_type == "score" else 0.0
        self.state.combo += 1
        self.state.total_correct += 1
        self.correct_in_level += 1
        score_line = self.scorer.score_right(level, self.state.combo, self.remaining_time, float(bonus))
        self.state.score += score_line.total
        self.last_feedback = f"回答正确：{question.explanation}\n得分：{score_line.explain()}"
        self.logger.info("答题正确：题目=%s，当前分数=%s", question.question_id, self.state.score)

    def handle_wrong(self, question: Question) -> None:
        level = self.current_level()
        if self.state.shield_available:
            self.state.shield_available = False
            self.state.combo = 0
            self.last_feedback = f"护盾抵消错误。正确答案是：{question.correct_answer()}。{question.explanation}"
            self.logger.info("护盾触发：题目=%s", question.question_id)
            return
        self.state.combo = 0
        self.state.total_wrong += 1
        self.wrong_in_level += 1
        self.state.lives -= 1
        penalty = self.scorer.penalty(level)
        self.state.score = max(0, self.state.score - penalty)
        self.last_feedback = f"回答错误。正确答案是：{question.correct_answer()}。{question.explanation}\n扣分：{penalty}"
        self.logger.info("答题错误：题目=%s，剩余生命=%s", question.question_id, self.state.lives)
        if self.state.lives <= 0 or self.wrong_in_level > level.mistake_limit:
            self.result = GameResult.DEFEAT
            self.last_feedback += "\n生命值或错误次数耗尽，闯关失败。"
            self.finish_to_leaderboard()
            self.logger.info("生命值或错误次数触发失败")

    def advance_or_finish(self) -> None:
        if self.result != GameResult.RUNNING:
            return
        level = self.current_level()
        # 本关是否通过只看本关正确数，不直接看总正确数，避免读档后跨关统计干扰关卡判定。
        if self.correct_in_level >= level.required_correct:
            self.level_completed_message = f"第 {level.level_id} 关完成，进入下一关。"
            if self.state.level_index >= len(LEVELS) - 1:
                self.result = GameResult.VICTORY
                self.last_feedback += "\n恭喜通关，完成机器学习知识挑战！"
                self.finish_to_leaderboard()
                self.logger.info("全部关卡通过，游戏胜利")
                return
            self.prepare_level(self.state.level_index + 1)
            return
        self.move_to_next_question()
        if self.question_pool_exhausted():
            self.result = GameResult.DEFEAT
            self.last_feedback += "\n本关题目已用尽但正确数不足，闯关失败。"
            self.finish_to_leaderboard()
            self.logger.info("题目用尽导致失败")

    def move_to_next_question(self) -> None:
        self.current_question_index += 1

    def question_pool_exhausted(self) -> bool:
        return self.current_question_index >= len(self.current_questions)

    def select_questions(self, topic: str, level_id: int) -> List[Question]:
        available = [
            question for question in QUESTION_BANK
            if question.question_id not in self.state.answered_questions
            and (question.topic == topic or question.level_hint == level_id or topic == "综合挑战")
        ]
        if len(available) < self.settings.question_count_per_level:
            available = [
                question for question in QUESTION_BANK
                if question.topic == topic or question.level_hint == level_id or topic == "综合挑战"
            ]
        random.shuffle(available)
        count = max(self.settings.question_count_per_level, self.current_level().required_correct + 2)
        return available[:count]
