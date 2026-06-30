# === 人机协作双人模式 ===
# Player A: 方向键 （玩家)  |  Player B: AI 自动决策
# B 每 N 步动一次，出口只能由 A 触发，B 在出口处被强制弹开
import pygame
import config
import sys
import random
from game.state import GameState
from render.core import render
from render.sprites import SpriteManager
from stable_baselines3 import PPO

# ================= 1. 初始化 =================
pygame.init()

screen = pygame.display.set_mode(
    (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
)
pygame.display.set_caption("Echoes _ floating in Summer [人机协作]")
clock = pygame.time.Clock()
running = True

state = GameState(two_player=True)

font = pygame.font.Font("font.ttf", 18)
game_over_font = pygame.font.Font("font.ttf", 42)
sprites = SpriteManager()

# AI 控制 Player B
ai_model = PPO.load("models/ppo_echoes_selfplay")
MOVES = {0: (0, -1), 1: (0, 1), 2: (-1, 0), 3: (1, 0)}
B_MOVE_EVERY = 2  # A 每走 2 步，B 动 1 步

# ================= 2. 辅助 =================
def player_alive(agent_id):
    hp = state.player_hp if agent_id == "A" else state.player_B_hp
    steps = state.left_steps if agent_id == "A" else state.player_B_left_steps
    return hp > 0 and steps > 0


def bounce_b_away_from_exit():
    """
    B 站在出口格子上 → 强制向远离出口的方向退一步。
    解决 OOD 问题：B 的训练环境里"到出口就下潜"，
    但在人机模式里它不能下潜，需要脚本接管。
    """
    bx, by = state.player_B_pos
    ex, ey = state.exit_pos

    # 计算远离出口的方向
    away = []
    if bx > 0:
        away.append((-1, 0))
    if bx < config.GRID_SIZE - 1:
        away.append((1, 0))
    if by > 0:
        away.append((0, -1))
    if by < config.GRID_SIZE - 1:
        away.append((0, 1))

    # 排除"更靠近出口"的方向
    good = []
    for dx, dy in away:
        nx, ny = bx + dx, by + dy
        old_dist = abs(bx - ex) + abs(by - ey)
        new_dist = abs(nx - ex) + abs(ny - ey)
        if new_dist >= old_dist:  # 至少不更近
            good.append((dx, dy))
    if not good:
        good = away  # fallback

    dx, dy = random.choice(good)
    state.move_agent("B", dx, dy)
    state.add_log("B 触碰不到真正的出口，退开了……")

# ================= 3. Game Loop =================
move_count = 0  # A 的总移动次数

while running:
    a_moved = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if player_alive("A"):
                if event.key == pygame.K_UP:
                    state.move_agent("A", 0, -1)
                    a_moved = True
                elif event.key == pygame.K_DOWN:
                    state.move_agent("A", 0, 1)
                    a_moved = True
                elif event.key == pygame.K_LEFT:
                    state.move_agent("A", -1, 0)
                    a_moved = True
                elif event.key == pygame.K_RIGHT:
                    state.move_agent("A", 1, 0)
                    a_moved = True

    # --- B 的行动 ---
    if a_moved:
        move_count += 1

    if a_moved and move_count % B_MOVE_EVERY == 0 and player_alive("B"):
        bx, by = state.player_B_pos

        # 出口处规则覆写：B 在出口格 → 强制弹开，不调 AI
        if [bx, by] == state.exit_pos:
            bounce_b_away_from_exit()
        else:
            obs_B = state.build_obs_for_agent("B")
            action, _ = ai_model.predict(obs_B, deterministic=False)
            dx, dy = MOVES[int(action)]

            # 如果 AI 决策会让 B 走进出口，80% 概率重定向
            target = [bx + dx, by + dy]
            if target == state.exit_pos and random.random() < 0.8:
                alt_dirs = [(0, -1), (0, 1), (-1, 0), (1, 0)]
                random.shuffle(alt_dirs)
                for adx, ady in alt_dirs:
                    ax, ay = bx + adx, by + ady
                    if (0 <= ax < config.GRID_SIZE and 0 <= ay < config.GRID_SIZE
                            and [ax, ay] != state.exit_pos
                            and [ax, ay] != state.player_pos):
                        dx, dy = adx, ady
                        break

            state.move_agent("B", dx, dy)

    # 状态检查
    if state.left_steps <= 0 and state.player_hp > 0:
        state.player_hp = 0
    if state.player_B_left_steps <= 0 and state.player_B_hp > 0:
        state.player_B_hp = 0

    # 渲染
    render(screen, state, font, game_over_font, sprites)

    pygame.display.flip()
    clock.tick(config.FPS)

pygame.quit()
sys.exit()
