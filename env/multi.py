import gymnasium as gym                                           
from gymnasium import spaces                                      
import numpy as np                                                
import config                                                     
from game.state import GameState                                        
                  
                                                                    
class EchoesMultiEnv(gym.Env):
    """                                                           
    双拾忆者竞争环境。                                            
    观测格式: (10, 16, 16) — 比单玩家多一个"对手位置"通道。       
    Agent A 由训练的 π 控制，Agent B 由对手池采样控制。           
    """                                                           
                                                                    
    def __init__(self):
        self.game = GameState(two_player=True)
                                                                    
        # 动作空间：4个方向                                       
        self.action_space = spaces.Discrete(4)                    
                                                                    
        # 观测空间：10通道 × 16×16                                
        self.observation_space = spaces.Box(                      
            low=0, high=1,                                        
            shape=(10, config.GRID_SIZE, config.GRID_SIZE),       
            dtype=np.float32,                                     
        )                                                         
                                                                    
    # ── 观测构建 ──                                              
    def get_obs_for(self, agent_id):                              
        """                                                       
        返回 agent_id 视角的观测。                                
        通道0 = 自己，通道9 = 对手。                              
        """                                                       
        obs = np.zeros((10, config.GRID_SIZE, config.GRID_SIZE),dtype=np.float32)                                                 
                  
        self_attr = self.game._agent_attr                         
        other = "B" if agent_id == "A" else "A"
                                                                    
        px, py = self_attr(agent_id, "pos")                       
        ox, oy = self_attr(other, "pos")                          
                                                                    
        # 通道0: 自己                                             
        obs[0, py, px] = 1.0                                      
        # 通道1: 出口                                             
        ex, ey = self.game.exit_pos
        obs[1, ey, ex] = 1.0                                      
        # 通道2: 敌人                                             
        for enemy in self.game.enemies:                           
            x, y = enemy["pos"]                                   
            obs[2, y, x] = enemy["hp"] / config.ENEMY_HP          
        # 通道3: 武器                                             
        for weapon in self.game.weapons:                          
            x, y = weapon["pos"]                                  
            obs[3, y, x] = 1.0                                    
        # 通道4: 回声                                             
        for item in self.game.ground_items:
            x, y = item["pos"]
            obs[4, y, x] = 1.0                                    
        # 通道5: 自己血量                                         
        obs[5, :, :] = self_attr(agent_id, "hp") /config.PLAYER_HP                                                  
        # 通道6: 自己攻击力                                       
        obs[6, :, :] = (10 + self_attr(agent_id, "weapon_bonus"))/ 30.0                                                            
        # 通道7: 剩余步数                                         
        obs[7, :, :] = self_attr(agent_id, "left_steps") / config.MAX_STEPS                                                  
        # 通道8: 深度                                             
        obs[8, :, :] = self.game.depth / 20.0                     
        # 通道9: 对手位置 ← 新增                                  
        obs[9, oy, ox] = 1.0                                      
                                                                    
        return obs                                                
                                                                    
    # ── Gym 接口 ──                                              
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)                                  
        self.game = GameState(two_player=True)                    
        return self.get_obs_for("A"), {}                          
                                                                    
    def step(self, action):                                       
        """                                                       
        action: int → Agent A 的动作。                            
        Agent B 的动作由外部调用 step_with_opponent() 提供。      
        """                                                       
        return self.step_with_opponent(action, action_B=None)     
                                                                    
    def step_with_opponent(self, action_A, action_B):             
        """同时执行两个 agent 的动作。action_B=None 时 B 不动。"""
        moves = {0: (0, -1), 1: (0, 1), 2: (-1, 0), 3: (1, 0)}    
                                                                    
        # A 移动                                                  
        dx, dy = moves[int(action_A)]                             
        self.game.move_agent("A", dx, dy)                         
                                                                    
        # B 移动                                                  
        if action_B is not None:                                  
            dx, dy = moves[int(action_B)]                         
            self.game.move_agent("B", dx, dy)                     
                                                                    
        # 奖励                                                    
        event_a = self.game.last_event                            
        reward = self._reward_for(event_a)                        
                                                                    
        # 终止条件：A 死亡 或 步数耗尽                            
        terminated = (self.game.player_hp <= 0)                   
        truncated = (self.game.left_steps <= 0)                   
                                                                    
        obs = self.get_obs_for("A")                               
        return obs, reward, terminated, truncated, {}             
                                                                    
    def _reward_for(self, event):                                 
        if event == "descend":                                    
            return config.REWARD_DESCEND                          
        elif event == "kill_enemy":                               
            return config.REWARD_KILL                             
        elif event == "get_weapon":                               
            return config.REWARD_PICKUP_WEAPON                    
        elif event == "hit_enemy":                                
            return config.REWARD_HIT_ENEMY                        
        elif event == "death":                                    
            return config.REWARD_DIE                              
        elif event == "pickup_echo":                              
            return config.REWARD_PICKUP_ECHO                      
        else:                                                     
            return config.REWARD_STEP                             
                                               