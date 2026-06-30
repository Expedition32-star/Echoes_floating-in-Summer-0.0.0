from stable_baselines3.common.env_checker import check_env
from env.single import EchoesEnv

env = EchoesEnv()
check_env(env)

print("环境检查通过")