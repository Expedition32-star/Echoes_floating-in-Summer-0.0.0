from stable_baselines3 import PPO
from env.single import EchoesEnv
import numpy as np

#配置
MODEL_PATH = "models/ppo_echoes_v5"
RUNS = 100

#加载模型
env = EchoesEnv()
model = PPO.load(MODEL_PATH)

#存储容器
depths = [] #每剧最终深度
kills = [] #每剧击杀数
echoes = [] #每剧收集回响数
steps_list =[] #每剧存活数

#主循环 
for run in range(RUNS):
    obs, _ = env.reset()
    done = False
    episode_steps =0
    episode_kills =0
    
    while not done and episode_steps < 10000: #为什么要加步数这个保险？
        action,_ = model.predict(obs,deterministic=True) #deterministic = True不做随机探索 --- 推理时关掉探索噪声，训练时需要探索，评估时需要稳定 --- 开deterministic
        action = int(action)
        obs, reward, terminated,truncated,_ = env.step(action)
        
        episode_steps+=1
        
        if env.game.last_event =="kill_enemy":
            episode_kills +=1
            
        done = terminated or truncated
        
    #结束记录数据
    depths.append(env.game.depth)
    kills.append(episode_kills)
    echoes.append(len(env.game.collected_echoes))
    steps_list.append(episode_steps)

#========输出报告============
print("\n" + "=" * 50)                                           
print(f"  评估报告 — {MODEL_PATH}")                              
print(f"  总局数: {RUNS}")                                       
print("=" * 50)                                                  
                                                                   
print(f"\n📊 下潜深度")                                          
print(f"   平均:  {np.mean(depths):.1f} 层")                     
print(f"   中位数: {np.median(depths):.0f} 层")                  
print(f"   最高:   {np.max(depths)} 层")                         
print(f"   最低:   {np.min(depths)} 层")                         
                                                                   
print(f"\n⚔️  击杀")                                              
print(f"   平均:  {np.mean(kills):.1f} 只")                      
print(f"   最高:   {np.max(kills)} 只")                          
print(f"   累计:   {np.sum(kills)} 只")                          
                                                                   
                                                                    
print(f"\n📖 回响收集")                                          
print(f"   平均:  {np.mean(echoes):.1f} 个")                     
print(f"   累计:   {np.sum(echoes)} 个")                         
                                                                   
print(f"\n👣 存活步数")                                          
print(f"   平均:  {np.mean(steps_list):.0f} 步")                 
print(f"   累计:   {np.sum(steps_list)} 步")                     
                                                                   
print(f"\n🏆 通关率 (>5层):  {sum(1 for d in depths if d > 5) / RUNS * 100:.1f}%")                                               
print(f"🏆 通关率 (>10层): {sum(1 for d in depths if d > 10) / RUNS * 100:.1f}%")                                               
print("=" * 50)