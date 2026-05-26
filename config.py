# === 常量：格子大小、颜色、速度 ===
#这里存放了一些需要的参数
# 地图
GRID_SIZE = 10        # 格子数量 10×10
CELL_SIZE = 52        # 每个格子的像素大小
FPS = 30             # 帧率

# 颜色（RGB）
COLOR_BG      = (18, 18, 28)   # 深色背景
COLOR_GRID    = (40, 40, 60)   # 格线
COLOR_PLAYER  = (130, 180, 255) # 拾忆者：蓝
COLOR_ENEMY   = (220, 80, 80)  # 怪物：红
COLOR_WEAPON  = (255, 210, 80)  # 武器：金
COLOR_EXIT    = (100, 220, 150) # 出口：绿

# 游戏数值
PLAYER_HP     = 100
ENEMY_DAMAGE  = 10
WEAPON_BONUS  = 15     # 拾取武器增加的攻击力
MAX_STEPS     = 200    # 一局最多步数（对应"一天"）

# 奖励（之后会改，先随便填）
REWARD_KILL   = +5
REWARD_DESCEND= +10
REWARD_DIE    = -20
REWARD_STEP   = -0.1  # 每步轻微惩罚，逼agent高效行动