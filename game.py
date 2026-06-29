#=== 游戏逻辑：移动、碰撞、奖励 ===
#在这里存储游戏数据 --->借助class来存储数据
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
        self.collected_echoes = [] #记录收集到的回响
        #list-2
        self.echo_fragments = [] #记录地图上的回响 -- 为什么现在是空的？
        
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
        
    def get_random_empty_position(self, occupied):
        while True:
            x = random.randint(0,config.GRID_SIZE-1)
            y = random.randint(0,config.GRID_SIZE-1)
            pos = (x,y)
            if pos not in occupied:
                occupied.add(pos)
                return [x,y]
        
    def generate_level(self):
        """
        生成当前楼层
        """
        self.enemies = []
        self.weapons = []
        self.echo_fragments = []

        occupied = set()

        occupied.add(tuple(self.player_pos))
        occupied.add(tuple(self.exit_pos))

        self.generate_enemies(occupied)
        self.generate_weapons(occupied)
        # 回响只通过击杀怪物掉落，不在地图随机生成
        
    def generate_enemies(self, occupied):
        enemy_num = random.randint(1, 3)

        for _ in range(enemy_num):
            enemy_pos = self.get_random_empty_position(occupied)
            scaled_hp = config.ENEMY_HP 
            enemy = {
                "pos": enemy_pos,
                "hp": scaled_hp,
                "damage": config.ENEMY_DAMAGE
                }
            self.enemies.append(enemy)
    def generate_weapons(self, occupied):
        weapon_num = random.randint(0, 2)
        for _ in range(weapon_num):
            weapon_pos = self.get_random_empty_position(occupied)
            weapon = {
                "pos": weapon_pos,
                "bonus": config.WEAPON_BONUS
                }
            self.weapons.append(weapon)
    def generate_echoes(self, occupied):
        echo_num = random.randint(1, 2)
        for _ in range(echo_num):
            echo_pos = self.get_random_empty_position(occupied)
            civilization = get_civilization(self.depth)
            tier = random.choice([
                "civilization",
                "individual"
                ])
            memory = random.choice(
                ECHO_FRAGMENTS[civilization][tier]
                )
            echo = EchoFragment(
                echo_id=f"{civilization}_{random.randint(1000,9999)}",
                pos=echo_pos,
                memory=memory,
                tier=tier,
                civilization=civilization,
                floor_found=self.depth
                )
            self.echo_fragments.append(echo)
            
        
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
        
        self.left_steps -=1    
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
                #self.left_steps -= 1  # ← 加这一行，攻击也消耗步数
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
                #self.left_steps-=1  ---------在训练时发现智能体学会“捷径”-一直撞墙不会死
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
            #-----b.Echo - 要在出口前面，优先级问题-----
        for echo in self.echo_fragments[:]:
            if self.player_pos == echo.pos:
                self.collected_echoes.append(echo)
                self.echo_fragments.remove(echo)
                self.last_event = "pickup_echo"
                self.add_log(f"📖回响{echo.memory}")
                break
            
        #-----C.检查出口-----
        if self.player_pos == self.exit_pos:
            self.add_log("你找到了出口，进入下一层……")
            self.day +=1
            self.depth +=1
            #self.player_hp = min(self.player_hp +25, config.PLAYER_HP)
            self.last_event = "descend"
            self.left_steps = config.MAX_STEPS
            #重置位置并生成新地图
            self.player_pos = [0,0]
            self.generate_level()
                
        #-----C.Echo-----
        for echo in self.echo_fragments[:]:
            if self.player_pos == echo.pos:
                self.collected_echoes.append(echo)
                self.echo_fragments.remove(echo)
                self.last_event = "pickup_echo"
                self.add_log(f"📖回响{echo.memory}")
                break
                
    def enemies_turn(self):
        """
        怪物回合：70%概率追向玩家，30%随机移动
        """
        directions = [(1,0),(-1,0),(0,1),(0,-1)]

        for enemy in self.enemies:
            # 追猎 AI：概率向玩家方向移动 ---- 增加追捕之后好像对智能体来说太难了
            if random.random() < 0.0:  
                diff_x = self.player_pos[0] - enemy['pos'][0]
                diff_y = self.player_pos[1] - enemy['pos'][1]
                # 选差距更大的轴移动
                if abs(diff_x) > abs(diff_y):
                    dx = 1 if diff_x > 0 else -1
                    dy = 0
                elif abs(diff_y) > abs(diff_x):
                    dx = 0
                    dy = 1 if diff_y > 0 else -1
                else:
                    # 距离相等，随机选一个轴
                    dx, dy = random.choice([(1,0),(-1,0),(0,1),(0,-1)])
            else:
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
       