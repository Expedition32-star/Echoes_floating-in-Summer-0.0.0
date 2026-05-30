#=== 游戏逻辑：移动、碰撞、奖励 ===
#在这里存储依稀游戏数据 --->借助class来存储数据
import config
import random

class GamaState:
    def __init__(self):
        #=========1.玩家自身状态==========
        self.player_pos = [0,0] #为什么用的是列表不是
        #=========2.游戏进程数据==========
        #=========3.地图上的实体==========