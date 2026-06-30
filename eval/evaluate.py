from stable_baselines3 import PPO
from env.single import EchoesEnv

env = EchoesEnv()

model = PPO.load("models/ppo_echoes_v3")
obs,info = env.reset()

done = False
while not done:
    action, _ = model.predict(obs)
    action = int(action.item())
    obs,reward, terminated,truncated,info = env.step(action)
    
    #print("-----------------------")
    #print("Action:",action)
    #print("Reward:",reward)
    #print("Position:",env.game.player_pos)  
    #print("Event:",env.game.last_event)
    
    done = terminated or truncated
    
print("Game Over")   