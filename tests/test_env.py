from env.single import EchoesEnv

env = EchoesEnv()

# ===================
# 1. Reset
# ===================
obs, _ = env.reset()

print("====== 初始状态 ======")
print("obs =", obs)
print()

# ===================
# 2. 强制击杀怪物
# ===================
enemy = env.game.enemies[0]

# 让怪物只剩1血
enemy["hp"] = 1

# 玩家站到怪物上方
env.game.player_pos = [5, 3]

# 向下攻击
obs, reward, terminated, truncated, _ = env.step(1)

print("====== 杀怪后 ======")
print("reward =", reward)
print("last_event =", env.game.last_event)
print()

print("地图上的Echo数量：")
print(len(env.game.echo_fragments))
print()

if env.game.echo_fragments:

    echo = env.game.echo_fragments[0]

    print("Echo内容：")

    try:
        print(echo.to_dict())
    except:
        print(vars(echo))

    print()

    print("Observation:")
    print(obs)
    print()

    print("echo_dx =", obs[9])
    print("echo_dy =", obs[10])
    print("echo_count =", obs[11])

print()

# ===================
# 3. 强制拾取Echo
# ===================
if env.game.echo_fragments:

    echo = env.game.echo_fragments[0]

    # 直接传送到Echo位置
    env.game.player_pos = echo.pos

    # 手动触发碰撞检测
    env.game.check_intersections()

    obs = env._get_obs()

    print("====== 拾取Echo后 ======")
    print("last_event =", env.game.last_event)

    print()

    print("收集到的Echo数量：")
    print(len(env.game.collected_echoes))

    print()

    print("地图剩余Echo数量：")
    print(len(env.game.echo_fragments))

    print()

    print("新的Observation:")
    print(obs)

    print()

    print("echo_dx =", obs[9])
    print("echo_dy =", obs[10])
    print("echo_count =", obs[11])

print()
print("====== 测试结束 ======")