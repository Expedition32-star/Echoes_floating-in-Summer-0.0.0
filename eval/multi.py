"""                                                               
Self-Play 评估：Agent A（训练模型）vs Agent B（训练模型 或 随机） 
"""                                                               
from stable_baselines3 import PPO
from env.multi import EchoesMultiEnv                              
import numpy as np                                                
                                                                    
# ================= 配置 =================                        
MODEL_PATH = "models/ppo_echoes_selfplay"                                
RUNS = 100                                                                                                                            
# ================= 加载 =================                        
env = EchoesMultiEnv()                                            
model = PPO.load(MODEL_PATH)                                                                                                          
# ================= 评估：训练模型 vs 自己 =================      
print("=" * 55)                                                   
print("  评估: Agent A (训练) vs Agent B (训练)")                 
print("=" * 55)                                                   
                                                                    
depths_A, depths_B = [], []                                       
kills_A, echoes_A = [], []
                                                                    
for run in range(RUNS):                                           
    obs_A, _ = env.reset()                                        
    done = False                                                  
    step = 0    
    kills = 0                                                     
                                                                    
    while not done and step < 2000:                               
        action_A, _ = model.predict(obs_A, deterministic=True)    
        obs_B = env.get_obs_for("B")                              
        action_B, _ = model.predict(obs_B, deterministic=True)    
                                                                    
        obs_A, reward, terminated, truncated, _ = env.step_with_opponent(int(action_A), int(action_B))
        if env.game.last_event == "kill_enemy":                   
            kills += 1                                            
        done = terminated or truncated                            
        step += 1                                                 
                                                                    
    depths_A.append(env.game.depth)                               
    kills_A.append(kills)                                         
    echoes_A.append(len(env.game.collected_echoes))               
                                                                    
    # B 的深度和 A 相同（当前机制下共同下潜）                     
                                                                    
print(f"  Agent A 平均深度:  {np.mean(depths_A):.1f}  (最高{np.max(depths_A)})")
print(f"  平均击杀:          {np.mean(kills_A):.1f}")             
print(f"  平均回声收集:      {np.mean(echoes_A):.1f}")            
print(f"  通关率 >5层:       {sum(1 for d in depths_A if d > 5) / RUNS * 100:.1f}%")                                                
print(f"  通关率 >10层:      {sum(1 for d in depths_A if d > 10) / RUNS * 100:.1f}%")                                               
                  
# ================= 评估：训练模型 vs 随机 =================      
print()         
print("=" * 55)                                                   
print("  评估: Agent A (训练) vs Agent B (随机乱走)")             
print("=" * 55)                                                   
                                                                    
depths_vs_random = []                                             
                                                                    
for run in range(RUNS):                                           
    obs_A, _ = env.reset()
    done = False                                                  
    step = 0    
                                                                    
    while not done and step < 2000:                               
        action_A, _ = model.predict(obs_A, deterministic=True)    
        action_B = np.random.randint(0, 4)  # B 随机              
                                                                    
        obs_A, reward, terminated, truncated, _ = env.step_with_opponent(int(action_A), action_B)                                                         
        done = terminated or truncated
        step += 1                                                 
                  
    depths_vs_random.append(env.game.depth)                       
                  
print(f"  平均深度:          {np.mean(depths_vs_random):.1f}(最高 {np.max(depths_vs_random)})")
print(f"  通关率 >5层:       {sum(1 for d in depths_vs_random if d> 5) / RUNS * 100:.1f}%")                                        
print(f"  通关率 >10层:      {sum(1 for d in depths_vs_random if d> 10) / RUNS * 100:.1f}%")                                       
print("=" * 55)