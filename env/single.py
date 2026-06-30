#关于RL环境设计（Enviroment Design）
import gymnasium as gym
from gymnasium import spaces
import numpy as np
import config

from game.state import GameState

class EchoesEnv(gym.Env):
    def __init__(self):
        self.game = GameState()
        self.action_space = spaces.Discrete(4)
        self.observation_space = spaces.Box(
            low = 0,
            high = 1,
            shape = (9, config.GRID_SIZE, config.GRID_SIZE), #grid-based 9层“通道” (通道数，高，宽) -- CNN
            dtype = np.float32,)
    def _get_obs(self):
        #(9,10,10,) 的numpy数组
        obs = np.zeros((9,config.GRID_SIZE, config.GRID_SIZE),dtype=np.float32)
        #0-玩家位置
        px, py = self.game.player_pos
        obs[0,px,py]=1.0
        #1-出口位置
        ex,ey = self.game.exit_pos
        obs[1,ex,ey] = 1.0
        #2-敌人位置+HP
        for enemy in self.game.enemies:
            x, y = enemy['pos']
            max_hp = config.ENEMY_HP + self.game.depth * 2
            obs[2,y,x] = min(enemy['hp'] / max(max_hp, 1), 1.0)
            
        #3-武器位置
        for weapon in self.game.weapons:
            x,y = weapon['pos']
            obs[3,y,x] = 1.0
            
        #4-回响位置
        for item in self.game.ground_items:
            x, y = item["pos"]
            obs[4, y, x] = 1.0
        
        #5-血量（全图广播）
        obs[5,:,:]=self.game.player_hp/config.PLAYER_HP
        
        #6-攻击力
        obs[6,:,:]=(10 + self.game.weapon_bonus) / 30.0
        
        #7-剩余步数
        obs[7,:,:]=self.game.left_steps / config.MAX_STEPS
        
        #8-深度
        obs[8,:,:]=self.game.depth/10.0
        return obs
    
    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.game = GameState()
        obs = self._get_obs()
       
        
        return obs,{}

    def step(self, action):
        
        old_depth = self.game.depth
        
        moves = {
        0:(0,-1),
        1:(0,1),
        2:(-1,0),
        3:(1,0)
    }
        
        def calculate_reward():
            if self.game.last_event == "descend":
                return config.REWARD_DESCEND
            elif self.game.last_event =="kill_enemy":
                return config.REWARD_KILL
            elif self.game.last_event =="get_weapon":
                return config.REWARD_PICKUP_WEAPON
            elif self.game.last_event =="hit_enemy":
                return config.REWARD_HIT_ENEMY
            elif self.game.last_event =="death":
                return config.REWARD_DIE
            elif self.game.last_event == "pickup_echo":
                return config.REWARD_PICKUP_ECHO
            else:
                return config.REWARD_STEP
        
        dx, dy = moves[action]
        self.game.move_player(dx, dy)
        
        obs = self._get_obs()
        reward = calculate_reward()
        
        terminated =(self.game.player_hp <=0)
        truncated =(self.game.left_steps <=0)

        return obs, reward, terminated, truncated, {}