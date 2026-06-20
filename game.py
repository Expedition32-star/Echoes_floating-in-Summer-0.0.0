#=== 游戏逻辑：移动、碰撞、奖励 ===
#在这里存储依稀游戏数据 --->借助class来存储数据
import config
import random
from echoes import (
    EchoFragment,
    ECHO_FRAGMENTS
)
from utils import get_civilization

class GameState:
    def __init__(self):
        #=========1.玩家自身状态==========
        self.player_pos = [0,0] #为什么用的是列表不是 --- mutable 列表是可变的
        self.player_hp = config.PLAYER_HP
        self.weapon_bonus = 0
        #========新增游戏日志+=========
        self.logs = ["你发现了时间的裂隙……"]
        
        ###====剧情相关===============
        self.last_event = None #增加事件标记，用于Env中的奖励设计
        #list-1
        self.collected_echoes = [] #记录收集到的回忆碎片（后续设计剧情时会用到）
        #list-2
        self.echo_fragments = []
        
        #=========2.游戏进程数据==========
        self.day = 1
        self.depth = 1
        self.left_steps = config.MAX_STEPS
        
        #=========3.地图上的实体==========
        self.exit_pos = [config.GRID_SIZE-1, config.GRID_SIZE-1] #出口位置  ，初始在右下角
        #list-3
        self.enemies = []
        #list-4
        self.weapons = []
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
            {"pos":[5,4], "hp":config.ENEMY_HP, "damage":config.ENEMY_DAMAGE}
        ]
        #放一把武器
        self.weapons = [
            {"pos":[2,7],"bonus":config.WEAPON_BONUS}
        ]
        
    def move_player(self, dx, dy):
        """
        接收移动指令（dx,dy表示在x,y方向上的变化量）
        e.g. move_player(1,0)表示向右移动一格，move_player(0,-1)表示向上移动一格
        """
        #有关标记事件
        self.last_event = None  #每次移动指令一来，就先把上次事件标记清空，等后续检查事件时再设置新的标记
        #1.计算目标位置距离
        target_x = self.player_pos[0] + dx
        target_y = self.player_pos[1] + dy
            
        #2.边界判断
        if 0<=target_x<config.GRID_SIZE  and 0<=target_y < config.GRID_SIZE:
            
            #增加--战斗判定
            attacked_enemy = None
            for enemy in self.enemies:
                if enemy['pos'] == [target_x, target_y]:
                    attacked_enemy = enemy
                    break
            if attacked_enemy:
                #打怪，玩家定在原地，进行回合制战斗
                #玩家基础攻击力设定在10 （这里先写死，后续考虑是否优化？）
                player_damage = 10 + self.weapon_bonus
                attacked_enemy['hp']-=player_damage
                self.left_steps -= 1  # ← 加这一行，攻击也消耗步数
                self.add_log(f"⚔️ 你攻击了怪物！造成 {player_damage} 点伤害，怪物剩余血量: {attacked_enemy['hp']}")
                self.last_event ="hit_enemy"
                
                if attacked_enemy['hp']<=0:
                    self.add_log("💀 记忆在消融，怪物化作了碎片...")
                    
                    civ = get_civilization(self.depth)
                    memory = random.choice(ECHO_FRAGMENTS[civ]['individual'])
                    echo = EchoFragment(
                        echo_id = f"{civ}_{random.randint(1000,9999)}",
                        pos = attacked_enemy["pos"].copy(),
                        memory = memory,
                        tier = "individual",
                        civilization = civ,
                        floor_found = self.depth
                        
                    )
                    self.echo_fragments.append(echo)
                    self.add_log("✨一段回响留在了原地")
                    self.enemies.remove(attacked_enemy)
                    self.last_event = "kill_enemy"
                    
            else:
                self.player_pos = [target_x, target_y] #这个坐标描述不确定是否准确（）
                self.left_steps -=1
                self.check_intersections()  #现在是用来检查武器和出口
                
                self.enemies_turn()
            
        
    def check_intersections(self):
        """
        检查玩家是否和当前地图上的其他元素重叠，从而触发事件
        """
        #-----A.检查武器-----
        for weapon in self.weapons:
            if self.player_pos == weapon["pos"]:
                self.weapon_bonus += weapon["bonus"]
                self.weapons.remove(weapon)
                self.last_event ="get_weapon"
                self.add_log(f"你捡到了武器！当前攻击力增加{weapon['bonus']}")
                break
        #-----B.检查出口-----
        if self.player_pos == self.exit_pos:
            self.add_log("你找到了出口，进入下一层……")
            self.day +=1
            self.depth +=1
            self.last_event = "descend"
            self.left_steps = config.MAX_STEPS
            #重置位置并生成新地图
            self.player_pos = [0,0]
            self.generate_level()
                
        #-----C.检查怪物-----
        # pass  ----? 不放这里了？
    
    def enemies_turn(self):
        """
        怪物回合：遍历所有存活的怪物，让他们随机走一步攻击玩家
        ！具体的关于每轮怪物的设置，还是要好好考虑一下和剧情的关联情况
        """
        directions = [(1,0),(-1,0),(0,1),(0,-1)]
        
        for enemy in self.enemies:
            dx, dy = random.choice(directions)
            target_x = enemy['pos'][0] + dx
            target_y = enemy['pos'][1] + dy
            
            if 0<=target_x<config.GRID_SIZE and 0<=target_y<config.GRID_SIZE:
                if [target_x,target_y] == self.player_pos:
                    self.player_hp -= enemy['damage']
                    self.add_log(f"🩸 怪物袭击了你！你失去了 {enemy['damage']} 点血量，当前血量: {self.player_hp}")
                
                    if self.player_hp<=0:
                        self.last_event = "death"
                        self.add_log("⬛ 你的意识消散在了裂隙中... 游戏结束。")
                else:
                    enemy['pos'] = [target_x, target_y]
    
    def add_log(self, message):
        """
        添加游戏日志
        """
        self.logs.append(message)
        
        if len(self.logs)>3:
            self.logs.pop(0)   
       