from stable_baselines3 import PPO
from env.single import EchoesEnv
from env.cnn import SmallGridCNN

env = EchoesEnv()

policy_kwargs = dict(
    features_extractor_class=SmallGridCNN,
    features_extractor_kwargs=dict(features_dim=128),
)

model = PPO(
    "CnnPolicy",
    env,
    verbose=1,
    policy_kwargs=policy_kwargs,
    tensorboard_log="./ppo_logs/",
)

model.learn(total_timesteps=1000)
print("冒烟测试通过！")
