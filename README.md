rea# 机器学习知识问答闯关系统

本系统是一款基于 Python 开发的机器学习知识问答闯关类桌面游戏软件。玩家使用用户账号登录后，可选择角色、地图和游戏难度，在多关卡地图中完成机器学习知识问答挑战。系统包含账号登录、本地存档、密码修改、排行榜、得分系统、音效开关、帮助说明、暂停继续、胜负判定、角色切换和地图切换等功能。

## （1）软件简介

软件名称：机器学习知识问答闯关系统

软件类型：桌面游戏系统

开发语言：Python

界面形式：GUI 图形界面

数据存储：本地 JSON 文件

系统主题：机器学习知识学习、问答闯关、积分排行

## （2）软件要求

系统：Windows 10 及以上 64 位系统；

运行环境：PyCharm 2020.1 及以上版本。

Python 3.10 及以上版本

tkinter==8.6

json==Python3.10内置模块

hashlib==Python3.10内置模块

pathlib==Python3.10内置模块

dataclasses==Python3.10内置模块

typing==Python3.10内置模块

datetime==Python3.10内置模块

uuid==Python3.10内置模块

random==Python3.10内置模块

re==Python3.10内置模块

本系统不依赖 scipy、scikit-learn、statsmodels 等第三方 Python 库。

当前测试环境：

```text
Windows 10/11
Python==3.13.5
tkinter==8.6
```

## （3）运行方式

进入项目目录：

```powershell
cd E:\CodexGenerated\2026-04-18-new-chat-2\ml_qa_challenge_game
```

启动系统：

```powershell
python app.py
```

如果 `python` 命令不可用，可尝试：

```powershell
py app.py
```

## （4）账号登录说明

系统启动后首先进入账号登录界面。

- 首次登录时，系统会自动创建账号。
- 新账号默认密码与账号相同。
- 例如账号为 `test01`，首次登录密码也应输入 `test01`。
- 若密码错误，系统会显示错误提示、清空密码框并要求重新输入。
- 登录后玩家名称自动使用当前账号，不再通过游戏设置修改玩家名称。
- 登录后可在开始界面点击“修改密码”修改当前账号密码。
- 不同账号拥有独立本地存档。

## （5）功能清单

- 账号登录
- 默认密码登录
- 密码错误反馈
- 修改密码
- 开始界面
- 游戏设置
- 多关卡闯关
- 机器学习知识题库
- 得分系统
- 连击系统
- 成就系统
- 排行榜
- 用户本地存档
- 音效开关
- 帮助说明
- 暂停/继续
- 胜负判定
- 角色切换
- 地图切换
- 游戏内地图场景展示

## （6）关卡与题库

系统包含 8 个闯关关卡：

1. 感知数据
2. 监督学习营地
3. 无监督森林
4. 评估峡谷
5. 特征工坊
6. 神经网络塔
7. 部署之门
8. 终局评审

题库内容覆盖机器学习基础、监督学习、无监督学习、模型评估、特征工程、深度学习、工程部署和综合挑战等知识点。

## （7）本地数据文件

系统运行后会在项目目录下生成 `runtime` 文件夹，用于保存本地运行数据。

```text
runtime/users.json              用户账号与密码哈希
runtime/settings.json           游戏设置
runtime/savegame_账号.json       当前账号本地存档
runtime/leaderboard.json        用户排行榜
runtime/game.log                运行日志（登录、存档、关卡流程等）
```

说明：`runtime` 文件夹属于运行时数据，不属于必须提交的源代码材料。

## （8）主要目录结构

```text
ml_qa_challenge_game
├─ app.py
├─ README.md
├─ docs
│  ├─ design.md
│  ├─ software_manual.md
│  └─ soft_copyright_note.md
└─ ml_qa_game
   ├─ __init__.py
   ├─ application.py
   ├─ screens.py
   ├─ engine.py
   ├─ models.py
   ├─ storage.py
   ├─ scoring.py
   ├─ content.py
   ├─ question_bank.py
   ├─ achievements.py
   ├─ audio.py
   ├─ ui.py
   ├─ knowledge_rules.py
   └─ logger.py
```

## （9）软著说明

工程源码超过 3000 行，包含可运行桌面游戏、账号登录、密码修改、本地存档、关卡系统、题库系统、得分系统、排行榜系统和图形界面。实际提交软著材料时，请按版权登记机构要求整理源代码页码、页眉、页脚和连续页。

建议提交材料前删除以下运行时目录：

```text
runtime
__pycache__
.idea
```
