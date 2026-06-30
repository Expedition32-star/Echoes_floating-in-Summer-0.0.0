# Echoes — 浮于夏日的回响

> **一个用强化学习回答哲学命题的实验。**
>
> 尝试用行为探讨"人为什么要继续前进"

---

## 项目概述

《Echoes / 回响》是一个 Roguelike 地牢探索游戏，同时也是一个 PPO 多智能体强化学习实验平台。

玩家（拾忆者）深入文明毁灭后留下的裂隙，与怪物战斗，收集记忆碎片（回响），一层层向下探索。AI 伙伴通过自对弈训练学会与你协作——它无法触碰出口，只能在旁守护。

**核心主题**：成长 / 记忆 / 文明 / 为什么继续前进

**两层分离**：游戏机制（武器=攻击力、怪物=障碍）与叙事文本（回声文字=世界观感受）互不干扰。

- 注：整体游戏机制、玩法实现、视觉展示还是需要再打磨思考。当前雏形还是很简陋，玩法没意思😭
---

## 世界观

| 概念 | 定义 |
|---|---|
| 回响（Echo） | 文明毁灭后留下的残影：怪物、记忆碎片、遗迹、武器、思想 |
| 拾忆者 | 玩家角色，任务不是拯救，而是寻找答案 |
| 裂隙 | 地牢结构，每层是一个文明残片 |
| 天数 | 时间流逝的叙事包装，对应 RL 的 episode 步数限制 |

四种文明形态随深度递进：

| 深度 | 文明 | 主题 |
|---|---|---|
| 1-2 层 | Speaker（言者） | 相信语言可以抵抗遗忘 |
| 3-5 层 | Builder（建造者） | 相信结构比语言更持久 |
| 6-7 层 | Forgetter（遗忘者） | 相信放下即是解脱 |
| 8 层+ | Listener（倾听者） | 不再追问，只是等待 |

---

## 视觉风格

**CRT 终端美学** — 冷蓝青单色调，直角边框，扫描线叠加。

- 配色：`#0a0e1a` 深蓝黑背景 → `#00d9ff` 青 → `#b4e6ff` 白青
- 无暖色（红/橙/黄），参考老式雷达屏幕、黑客终端、80 年代示波器
- 精灵图：6 张像素 PNG（地板 / 玩家 / 怪物 / 武器 / 出口 / 回响）

---

## 游戏机制

| 项目 | 说明 |
|---|---|
| 地图 | 16×16 格子，Roguelike 随机生成 |
| 动作 | 4 方向移动（上/下/左/右） |
| 拾取 | 走到格子自动触发，不消耗独立动作 |
| 结局 | HP 归零 或 步数耗尽（200 步），比较下潜层数 |
| 协作模式 | Player A（人类，方向键）+ Player B（AI 自动决策） |

**每层生成**：出口 ×1、怪物 1-3 只、武器 0-2 把、文明级回响 2-3 个。

**怪物 AI**：深度 ≤7 随机漫步，8-15 层 25% 追猎概率，16 层+ 40% 追猎概率（课程学习）。

---

## 强化学习架构

### 观测空间

10 通道 × 16×16 网格观测矩阵：

```
通道 0:  自己位置       通道 5:  自己 HP（全图广播）
通道 1:  出口位置       通道 6:  自己攻击力
通道 2:  敌人（含 HP）  通道 7:  剩余步数
通道 3:  武器位置       通道 8:  当前深度
通道 4:  回响位置       通道 9:  对手位置（自对弈新增）
```

所有值归一化到 `[0, 1]`。

### 特征提取器

`SmallGridCNN`：2 层 CNN（9→16→32 channels，kernel=3，padding=1）

> 标准 NatureCNN 要求输入 ≥36×36，16×16 网格必须用定制 CNN。

### 算法

**PPO (Proximal Policy Optimization)** via stable-baselines3

| 参数 | 值 |
|---|---|
| 算法 | PPO + CnnPolicy |
| 折扣因子 γ | 0.99 |
| GAE λ | 0.95 |
| 学习率 | 3e-4 |
| Batch Size | 64 |
| 总训练步数 | 500K |

选择 PPO 而非 DQN：自对弈场景下对手策略持续变化，PPO 训练更稳定。

### 奖励函数

```python
REWARD_DESCEND  = +15    # 下潜（主目标，权重最高）
REWARD_KILL     = +5     # 击杀怪物
REWARD_HIT      = +0.5   # 每次命中（减少稀疏性）
REWARD_WEAPON   = +3     # 拾取武器
REWARD_ECHO     = +2     # 拾取回响（叙事奖励）
REWARD_DIE      = -30    # 死亡（强惩罚）
REWARD_STEP     = -0.05  # 每步轻微惩罚（鼓励高效）
```

---

## 训练历程

### 阶段一：单智能体（~5 次迭代）

**问题**：初始 agent 学会做"跑者"——直奔出口，无视一切。

**诊断**：
1. 怪物不堵路 → 不下潜不需要战斗
2. 奖励稀疏 → policy collapse，只学按右键
3. `ent_coef=0.05` 过高 → 策略完全依赖噪声
4. NatureCNN 不支持 10×10/16×16 网格

**解决**：
- 自建 SmallGridCNN 特征提取器
- 步数扣减移到边界检查之前（杜绝撞墙刷步数）
- 引入课程学习（怪物追猎概率随深度递增）
- 移除 ent_coef，简化环境

### 阶段二：自对弈多智能体

**架构**：SelfPlayWrapper 模式——不修改 SB3 训练循环，在 `env.step` 中注入对手动作。

```
Agent A: 当前正在训练的 π
Agent B: 70% 当前 π + 30% 历史快照池（随机抽取）
```

**对手池**：每 50K 步保存检查点到 `checkpoints/`，最多保留 5 个历史快照。

> 观察：训练中 agent 学会了"合作"——一方找到出口后，双方一起下潜。这是由机制（共享出口触发）自然产生的涌现行为。

### 阶段三：人机协作部署

部署时的 OOD 问题：训练中 agent 走到出口 = 下潜，人机模式中出口只对人触发。

**解决**：
- B 在出口格强制弹开（脚本覆写）
- AI 走向出口时 80% 概率重定向
- B 每 2 步 A 移动才动 1 步（节奏控制）

---

## 项目结构

```
Echoes_floating/
├── main.py                  # 游戏入口（人机协作模式）
├── config.py                # 全局常量 + 回响文本库
├── CLAUDE.md                # 设计权威文档
├── font.ttf                 # 中文字体
├── game/
│   ├── state.py             # GameState + 辅助函数
│   ├── echoes.py            # EchoFragment 类
│   └── utils.py             # get_civilization 深度→文明映射
├── render/
│   ├── core.py              # CRT 终端渲染 + 动画系统
│   ├── sprites.py           # SpriteManager
│   └── assets/              # 6 张精灵 PNG
├── env/
│   ├── single.py            # EchoesEnv（单智能体）
│   ├── multi.py             # EchoesMultiEnv（双智能体）
│   └── cnn.py               # SmallGridCNN 特征提取器
├── train/
│   ├── single.py            # 单智能体训练
│   ├── multi.py             # Self-play 训练 + Checkpoint 回调
│   └── selfplay.py          # 自对弈验证
├── eval/
│   ├── baseline.py          # 单智能体评估（100 局）
│   ├── multi.py             # 双智能体评估
│   └── evaluate.py          # 快速评估
├── tests/
│   ├── test_env.py          # 环境冒烟测试
│   ├── check.py             # Gym API 合规检查
│   └── check2.py            # CNN+PPO 整合冒烟测试
├── models/                  # 训练好的模型权重
├── checkpoints/             # 自对弈对手池快照
└── .venv/                   # Python 虚拟环境
```

---

## 快速开始

```bash
# 1. 克隆
git clone <repo-url> && cd Echoes_floating

# 2. 创建虚拟环境
python3 -m venv .venv && source .venv/bin/activate

# 3. 安装依赖
pip install pygame gymnasium stable-baselines3 numpy

# 4. 运行游戏（人机协作）
python main.py
```

**操作**：方向键控制 Player A，AI 自动控制 Player B。
- 玩家通过键盘方向键移动主角收集“回响”（剧情相关的碎片），探索每层地图的出口，实现下潜

---

## 训练命令

```bash
# 单智能体训练
python train/single.py

# 自对弈双智能体训练
python train/multi.py

# 评估
python eval/baseline.py      # 单智能体 100 局报告

# 查看训练曲线
tensorboard --logdir ./ppo_logs/
```

---

## 技术栈

| 模块 | 工具 |
|---|---|
| 游戏渲染 | pygame |
| RL 环境 | 自定义 Gymnasium 封装 |
| RL 算法 | PPO, stable-baselines3 |
| 神经网络 | PyTorch CNN |
| 多智能体 | Self-play + 历史对手池 |
| 监控 | TensorBoard / matplotlib |

---

## 叙事参考

**哲学**：加缪《西西弗神话》· 博尔赫斯《沙之书》《巴别图书馆》· 刘慈欣《带上她的眼睛》

**游戏**：《空洞骑士》（碎片叙事）·《黑暗之魂》（道具文字藏世界观）

**影像**：今敏《千年女优》（追寻本身比到达重要）· 押井守《攻壳机动队》（记忆与身份）

> 记忆碎片文字的写作原则：**只呈现，不解释。**
>
> 好的例子："这里曾经是一座图书馆。"
> 坏的例子："这里曾经是一座图书馆，提醒我们知识的重要性。"

---

## License

MIT
