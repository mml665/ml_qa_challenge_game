from __future__ import annotations
from .models import Character, LevelConfig, MapTheme

CHARACTERS = [
    Character("analyst", "数据分析师", "稳健的知识探索者，适合第一次游玩。", "#2f6f9f", "score", 0.08),
    Character("engineer", "算法工程师", "擅长高压推理，每关额外获得时间。", "#257a4b", "time", 20),
    Character("guardian", "模型守护者", "重视可靠性，每关可抵消一次错误。", "#8a4f9f", "shield", 1),
    Character("researcher", "深度学习研究员", "连击时更容易获得高分。", "#a55d2a", "score", 0.12),
]

MAP_THEMES = [
    MapTheme("campus", "学习校园", "从基础概念起步，沿知识小径完成闯关。", "#eef6f7", "#a7c7d9", "#2f6f9f", "#de7a45"),
    MapTheme("lab", "算法实验室", "在实验台之间穿梭，验证模型假设。", "#f1f4ef", "#aac8a0", "#257a4b", "#c13f3f"),
    MapTheme("cloud", "云端算力城", "在云端节点间推进，挑战工程化知识。", "#f5f1f7", "#c8b0d7", "#8a4f9f", "#4274aa"),
    MapTheme("factory", "智能工厂", "面向真实场景，完成评估与部署任务。", "#f7f3ec", "#d3b483", "#a55d2a", "#2f6f9f"),
]

LEVELS = [
    LevelConfig(1, "感知数据", "机器学习基础", 3, 150, 3, 1.0, "campus", "理解样本、标签、特征和泛化。"),
    LevelConfig(2, "监督学习营地", "监督学习", 4, 160, 3, 1.15, "campus", "掌握分类、回归、训练集和验证集。"),
    LevelConfig(3, "无监督森林", "无监督学习", 4, 165, 3, 1.25, "lab", "辨析聚类、降维和异常检测。"),
    LevelConfig(4, "评估峡谷", "模型评估", 5, 170, 2, 1.35, "lab", "理解准确率、召回率、F1、ROC 和交叉验证。"),
    LevelConfig(5, "特征工坊", "特征工程", 5, 175, 2, 1.45, "factory", "处理缺失值、编码、标准化和特征选择。"),
    LevelConfig(6, "神经网络塔", "深度学习", 5, 180, 2, 1.6, "cloud", "挑战激活函数、反向传播、卷积和过拟合。"),
    LevelConfig(7, "部署之门", "工程部署", 6, 190, 2, 1.8, "factory", "完成模型上线、监控、漂移和安全。"),
    LevelConfig(8, "终局评审", "综合挑战", 7, 210, 1, 2.0, "cloud", "综合应用机器学习知识，完成最终问答闯关。"),
]

def get_character(code: str) -> Character:
    for character in CHARACTERS:
        if character.code == code:
            return character
    return CHARACTERS[0]

def get_map(code: str) -> MapTheme:
    for theme in MAP_THEMES:
        if theme.code == code:
            return theme
    return MAP_THEMES[0]

def level_by_index(index: int) -> LevelConfig:
    safe_index = max(0, min(index, len(LEVELS) - 1))
    return LEVELS[safe_index]
