import gymnasium as gym
from gymnasium import spaces
import numpy as np
import config

from game import GameState

class EchoesEnv(gym.Env):
    def __init__(self):
        self.game = GameState()
        self.action_space = spaces.Discrete(4)
        self.observation_space = spaces.Box(
            low = -1,
            high = 1,
            shape = (10,),
            dtype = np.float32,)
    def _get_obs(self):
        #玩家位置
        player_x, player_y = self.game.player_pos
        
        #出口位置
        exit_dx = (self.game.exit_pos[0] - player_x) / config.GRID_SIZE
        exit_dy = (self.game.exit_pos[1] - player_y) / config.GRID_SIZE
        
        #玩家血量
        hp = self.game.player_hp / config.PLAYER_HP
        
        #怪物信息
        enemy_dx = 0
        enemy_dy = 0
        enemy_hp = 0
        if self.game.enemies:
            enemy = self.game.enemies[0]
            enemy_dx = (enemy['pos'][0] - player_x)/config.GRID_SIZE
            enemy_dy = (enemy['pos'][1] - player_y)/config.GRID_SIZE
            enemy_hp = enemy['hp']/config.ENEMY_HP
        
        #武器信息
        weapon_dx = 0
        weapon_dy = 0
        if self.game.weapons:
            weapon = self.game.weapons[0]
            weapon_x, weapon_y = weapon['pos']
            weapon_dx = (weapon_x - player_x) / config.GRID_SIZE
            weapon_dy = (weapon_y - player_y) / config.GRID_SIZE
        
        #层数
        depth = self.game.depth/10
        
        obs = np.array([
            exit_dx, exit_dy,
            hp,
            enemy_dx, enemy_dy, enemy_hp,
            weapon_dx, weapon_dy,
            depth
        ], dtype=np.float32)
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
            else:
                return config.REWARD_STEP
        
        dx, dy = moves[action]
        self.game.move_player(dx, dy)
        
        obs = self._get_obs()
        reward = calculate_reward()
        
        terminated =(self.game.player_hp <=0)
        truncated =(self.game.left_steps <=0)

        return obs, reward, terminated, truncated, {}