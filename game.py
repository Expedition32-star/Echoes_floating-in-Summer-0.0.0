#=== 游戏逻辑：移动、碰撞、奖励 ===
#在这里存储依稀游戏数据 --->借助class来存储数据
import config
import random

class GamaState:
    def __init__(self):
        #=========1.玩家自身状态==========
        self.player_pos = [0,0] #为什么用的是列表不是
        self.player_hp = config.PLAYER_HP
        self.weapon_bonus = 0
        
        #=========2.游戏进程数据==========
        self.day = 1
        self.depth = 1
        self.left_steps = config.MAX_STEPS
        
        #=========3.地图上的实体==========
        self.exit_pos = [config.GRID_SIZE-1, config.GRID_SIZE-1] #出口位置  ，初始在右下角
        self.enemies = []
        self.weapon = []
        #游戏一启动就生成一层地图
        self.generate_level()
        
        def generate_level(self):
            """
            负责生成当前深度的地图元素
            为了测试方便，这里先写死（硬编码）它们的位置
            系统跑通之后，用random修改
            """
            #放一只怪物
            self.enemies = [
                {"pos":[5,4], "hp":30, "damage":config.ENEMY_DAMAGE}
            ]
            #放一把武器
            self.weapon = [
                {"pos":[2,7],"bonus":config.WEAPON_BONUS}
            ]