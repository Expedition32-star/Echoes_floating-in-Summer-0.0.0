# === 常量：格子大小、颜色、速度 ===
#这里存放了一些需要的参数
# 地图
GRID_SIZE = 10        # 格子数量 10×10
CELL_SIZE = 80        # 每个格子的像素大小
FPS = 30  # 帧率

# ===== UI =====
UI_HEIGHT = 60
SIDEBAR_WIDTH = 300
SCREEN_WIDTH = GRID_SIZE * CELL_SIZE + SIDEBAR_WIDTH
SCREEN_HEIGHT = GRID_SIZE * CELL_SIZE + UI_HEIGHT
LOG_AREA_HEIGHT = 220

# 颜色（RGB）
COLOR_BG      = (18, 18, 28)   # 深色背景
COLOR_GRID    = (40, 40, 60)   # 格线
COLOR_PLAYER  = (130, 180, 255) # 拾忆者：蓝
COLOR_ENEMY   = (220, 80, 80)  # 怪物：红
COLOR_WEAPON  = (255, 210, 80)  # 武器：金
COLOR_EXIT    = (100, 220, 150) # 出口：绿

# 游戏数值
PLAYER_HP     = 100
ENEMY_HP = 30
ENEMY_DAMAGE  = 10
WEAPON_BONUS  = 15     # 拾取武器增加的攻击力
MAX_STEPS     = 200    # 一局最多步数（对应"一天"）

# 奖励重新设计（思路版）

# 核心目标：鼓励下潜
REWARD_DESCEND = +15      # 下潜是主要目标，权重最高

# 战斗奖励：打怪有意义，但不是主要目的
REWARD_KILL   = +5        # 击杀怪物
REWARD_HIT_ENEMY = +0.5     # 每次打到怪物都有小信号（减少稀疏性）

# 资源奖励
REWARD_PICKUP_WEAPON = +3  # 拾取武器本身就值得奖励
REWARD_PICKUP_ECHO = +2

# 惩罚
REWARD_DIE    = -30       # 死亡惩罚要明显大于耗尽步数
REWARD_STEP   = -0.05     # 稍微降低，避免压制探索

# 血量惩罚（中间信号，减少稀疏性）——在step里动态计算
# 每次受伤扣除：-伤害值 × 0.1
# 比如受到10点伤害 → 额外 -1 的即时惩罚