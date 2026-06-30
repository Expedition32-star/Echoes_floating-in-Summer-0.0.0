from stable_baselines3 import PPO
from env.single import EchoesEnv
from env.cnn import SmallGridCNN

env = EchoesEnv()

policy_kwargs = dict(
    features_extractor_class = SmallGridCNN,
    features_extractor_kwargs=dict(features_dim=128),
)

#神经网络先选的Cnn,PPO去决定如何更新参数
model = PPO(
    "CnnPolicy",   
    env,
    verbose=1,
    policy_kwargs=policy_kwargs,
    tensorboard_log="./ppo_logs/", #后面看训练曲线
    #ent_coef=0.05 #增大探索，“策略太确定就惩罚”，防止**策略坍塌**
)

model.learn(total_timesteps=500000)
model.save("models/ppo_echoes_v5")
print("模型保存成功！")