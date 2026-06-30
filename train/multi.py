"""                                                               
  Self-Play 双拾忆者训练脚本                                        
  - 当前策略 π 控制 Agent A                                         
  - Agent B: 70% 用 π，30% 从对手池随机抽取旧快照                   
  - 每 50k 步自动保存快照到对手池                                     
  """                                                               
import os                                                         
import random                                                     
import gymnasium as gym                                           
import numpy as np                                                
from stable_baselines3 import PPO                                 
from stable_baselines3.common.callbacks import BaseCallback       
from env.multi import EchoesMultiEnv
from env.cnn import SmallGridCNN                               
                                                                    
# ==================== 1. Self-Play Wrapper ====================  
class SelfPlayWrapper(gym.Wrapper):                               
    """         
    包装 EchoesMultiEnv，在 step() 内为 Agent B 自动生成动作              
    """                                                                                                                              
    def __init__(self, env: EchoesMultiEnv):                      
        super().__init__(env)
        self.current_model = None   # 由外部设置                  
        self.opponent_pool = []     # [(model, path), ...]        
                                                                    
    def set_opponent(self, model, pool):                          
        """每轮训练前调用，更新当前模型和对手池"""                
        self.current_model = model                                
        self.opponent_pool = pool                                 
                                                                    
    def step(self, action_A):                                     
        # ── 决定 Agent B 的动作 ──                               
        obs_B = self.env.get_obs_for("B")                         
                                                                    
        if self.opponent_pool and random.random() >= 0.7:         
            # 30% 概率从对手池随机抽旧快照                        
            old_model, _ = random.choice(self.opponent_pool)      
            action_B, _ = old_model.predict(obs_B,deterministic=False)                                              
        else:                                                     
            # 70% 自我对弈                                        
            action_B, _ = self.current_model.predict(obs_B,deterministic=False)                                              
                                                                    
        action_B = int(action_B)                                  
        action_A = int(action_A)
                                                                    
        # ── 同时执行 ──                                          
        return self.env.step_with_opponent(action_A, action_B)    
                                                                    
    def reset(self, **kwargs):                                    
        obs, info = self.env.reset(**kwargs)                      
        return obs, info                                          
                                                                    
                                                                    
  # ==================== 2. 快照回调 ====================           
class CheckpointCallback(BaseCallback):                           
    """
    每 checkpoint_interval 步保存模型到对手池。                   
    """                                                           
                                                                    
    def __init__(self, save_dir, interval, pool_ref, verbose=1):  
        super().__init__(verbose)
        self.save_dir = save_dir                                  
        self.interval = interval                                  
        self.pool = pool_ref                                      
        self.step_counter = 0                                     
                                                                    
    def _on_step(self) -> bool:                                   
        self.step_counter += 1                                    
        if self.step_counter % self.interval == 0:                
            path = os.path.join(self.save_dir,f"ckpt_{self.step_counter}.zip")                                  
            self.model.save(path)                                 
            # 加载为独立模型加入对手池（不污染训练中的模型）      
            loaded = PPO.load(path)                               
            self.pool.append((loaded, path))                      
            # 池子最多保留 5 个旧快照，避免内存爆炸               
            if len(self.pool) > 5:                                
                self.pool.pop(0)                                  
            if self.verbose:                                      
                print(f"[Checkpoint] 保存 {path}，池大小{len(self.pool)}")                                                
        return True                                                        
  # ==================== 3. 主训练流程 ==================         
def main():                                                       
    os.makedirs("./checkpoints", exist_ok=True)                                                              
    # 对手池：存储 (model, path) 的列表                           
    opponent_pool = []                                                                                                           
    # 创建环境 + 包装                                             
    env = EchoesMultiEnv()                                        
    env = SelfPlayWrapper(env)                                                                                                      
    # 模型（10通道 CNN 自动适配）                                 
    policy_kwargs = dict(                                         
        features_extractor_class=SmallGridCNN,                    
        features_extractor_kwargs=dict(features_dim=128),         
    )                                                             
                                                                    
    model = PPO(                                                  
        "CnnPolicy",                                              
        env,                                                      
        verbose=1,
        policy_kwargs=policy_kwargs,                              
        n_steps=2048,                                             
        tensorboard_log="./ppo_logs_multi/",                      
    )                                                             
                                                                    
    # 注入当前模型到 wrapper（model.learn()会用同一个模型生成动作）
    env.set_opponent(model, opponent_pool)                        
                                                                    
    # 回调：每 50000 步存一个快照                                 
    checkpoint_cb = CheckpointCallback(                           
        save_dir="./checkpoints",                                 
        interval=50000,
        pool_ref=opponent_pool,                                   
        verbose=1,
    )                                                             
                  
    # 训练                                                        
    model.learn(
        total_timesteps=500000,                                   
        callback=checkpoint_cb,                                   
    )                                                             
                                                                    
    model.save("models/ppo_echoes_selfplay")                             
    print("Self-Play 模型保存成功！")
                                                                    
                                                                    
if __name__ == "__main__":
    main()