#=== 游戏逻辑：移动、碰撞、奖励 ===
#在这里存储依稀游戏数据 --->借助class来存储数据
import config
import random

class GameState:
    def __init__(self):
        #=========1.玩家自身状态==========
        self.player_pos = [0,0] #为什么用的是列表不是 --- mutable 列表是可变的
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
        
    def move_player(self, dx, dy):
        """
        接收移动指令（dx,dy表示在x,y方向上的变化量）
        e.g. move_player(1,0)表示向右移动一格，move_player(0,-1)表示向上移动一格
        """
        #1.计算目标位置距离
        target_x = self.player_pos[0] + dx
        target_y = self.player_pos[1] + dy
            
        #2.边界判断
        if 0<=target_x<config.GRID_SIZE  and 0<=target_y < config.GRID_SIZE:
        #合法才会更新
            self.player_pos[0] = target_x
            self.player_pos[1]= target_y
                
            self.left_steps -= 1
            self.check_intersections()
        
    def check_intersections(self):
        """
        检查玩家是否和当前地图上的其他元素重叠，从而触发事件
        """
        #-----A.检查武器-----
        for weapon in self.weapon:
            if self.player_pos == weapon["pos"]:
                self.weapon_bonus += weapon["bonus"]
                self.weapon.remove(weapon)
                print(f"你捡到了武器！当前攻击力增加{weapon['bonus']}")
                break
        #-----B.检查出口-----
        if self.player_pos == self.exit_pos:
            print("你找到了出口，进入下一层……")
            self.day +=1
            self.depth +=1
            self.left_steps = config.MAX_STEPS
            #重置位置并生成新地图
            self.player_pos = [0,0]
            self.generate_level()
                
        #-----C.检查怪物-----
             
       