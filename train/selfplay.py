from stable_baselines3 import PPO
from env.multi import EchoesMultiEnv
from train.multi import SelfPlayWrapper
from env.cnn import SmallGridCNN                               
                                                                    
env = EchoesMultiEnv()                                            
env = SelfPlayWrapper(env)                                        
                                                                    
# 先建模型，再注入 wrapper                                        
policy_kwargs = dict(                                             
    features_extractor_class=SmallGridCNN,                        
    features_extractor_kwargs=dict(features_dim=128),             
)                                                                 
model = PPO('CnnPolicy', env, policy_kwargs=policy_kwargs)        
env.set_opponent(model, [])   # ← 关键：注入模型                  
                                                                    
obs, _ = env.reset()                                              
print(f'观测形状: {obs.shape}')                                   
                                                                    
done = False                                                      
steps = 0                                                         
while not done and steps < 500:                                   
    obs, reward, terminated, truncated, _ = env.step(0)           
    done = terminated or truncated                                
    steps += 1                                                    
print(f'单局 {steps} 步，深度 {env.env.game.depth}')              
print('双玩家环境管道正常！')