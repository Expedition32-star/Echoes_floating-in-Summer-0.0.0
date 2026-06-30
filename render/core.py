import pygame
import config
# =====================================================
# UI主入口
# =====================================================
def render(screen, state, font, game_over_font, sprites):

    screen.fill(config.COLOR_BG)

    draw_header(screen, state, font)
    draw_map(screen, state, sprites)
    draw_sidebar(screen, state, font)
    draw_logs(screen, state, font)

    if state.player_hp <= 0:
        draw_game_over(screen, game_over_font)
# =====================================================
# Header
# =====================================================
def draw_header(screen, state, font):

    pygame.draw.rect(
        screen,
        (22, 22, 35),
        (0, 0, config.SCREEN_WIDTH, config.UI_HEIGHT)
    )

    pygame.draw.line(
        screen,
        (60, 60, 80),
        (0, config.UI_HEIGHT),
        (config.SCREEN_WIDTH, config.UI_HEIGHT),
        2
    )

    title = font.render(
        "Echoes _ floating in Summer",
        True,
        (235, 235, 235)
    )

    screen.blit(title, (20, 18))


# =====================================================
# MAP
# =====================================================

def draw_map(screen, state, sprites):

    offset_x = 0
    offset_y = config.UI_HEIGHT

    # ---- 地板纹理 ----
    floor_tile = sprites.get("floor")
    for tx in range(config.GRID_SIZE):
        for ty in range(config.GRID_SIZE):
            screen.blit(
                floor_tile,
                (offset_x + tx * config.CELL_SIZE,
                 offset_y + ty * config.CELL_SIZE)
            )

    # ---- 网格线 ----
    for x in range(config.GRID_SIZE):
        for y in range(config.GRID_SIZE):
            rect = pygame.Rect(
                offset_x + x * config.CELL_SIZE,
                offset_y + y * config.CELL_SIZE,
                config.CELL_SIZE,
                config.CELL_SIZE
            )
            pygame.draw.rect(screen, config.COLOR_GRID, rect, 1)

    # ---- 出口 ----
    ex, ey = state.exit_pos
    screen.blit(
        sprites.get("exit"),
        (offset_x + ex * config.CELL_SIZE, offset_y + ey * config.CELL_SIZE)
    )

    # ---- 武器 ----
    for w in state.weapons:
        x, y = w["pos"]
        screen.blit(
            sprites.get("weapon"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # ---- 回响碎片 ----
    for echo in state.echo_fragments:
        x, y = echo.pos
        screen.blit(
            sprites.get("echo"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # ---- 怪物 ----
    for e in state.enemies:
        x, y = e["pos"]
        screen.blit(
            sprites.get("enemy"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # ---- 玩家 A (WASD) ----
    px, py = state.player_pos
    screen.blit(
        sprites.get("player"),
        (offset_x + px * config.CELL_SIZE, offset_y + py * config.CELL_SIZE)
    )

    # ---- 玩家 B (方向键) —— 半透明+标记区分 ----
    if state.two_player:
        bx, by = state.player_B_pos
        b_sprite = sprites.get("player").copy()
        b_sprite.set_alpha(180)  # 半透明区分
        screen.blit(
            b_sprite,
            (offset_x + bx * config.CELL_SIZE, offset_y + by * config.CELL_SIZE)
        )
        # B 标签
        label = pygame.font.Font(None, 22).render("B", True, (255, 200, 80))
        screen.blit(
            label,
            (offset_x + bx * config.CELL_SIZE + config.CELL_SIZE - 18,
             offset_y + by * config.CELL_SIZE + 2)
        )


# =====================================================
# SIDEBAR
# =====================================================

def draw_sidebar(screen, state, font):

    sidebar_x = config.GRID_SIZE * config.CELL_SIZE

    pygame.draw.rect(
        screen,
        (28, 28, 42),
        (
            sidebar_x,
            config.UI_HEIGHT,
            config.SIDEBAR_WIDTH,
            config.GRID_SIZE * config.CELL_SIZE
        )
    )

    y = config.UI_HEIGHT + 30

    infos = [
        f"A HP: {state.player_hp}  |  ATK: {10 + state.weapon_bonus}",
        f"B HP: {state.player_B_hp}  |  ATK: {10 + state.player_B_weapon_bonus}",
        f"DAY: {state.day}  |  DEPTH: {state.depth}",
        f"A STEP: {state.left_steps}",
        f"ENEMY: {len(state.enemies)}  |  WEAPON: {len(state.weapons)}",
        f"A ECHO: {len(state.collected_echoes)}  |  B ECHO: {len(state.player_B_collected_echoes)}",
    ]

    for t in infos:
        surf = font.render(t, True, (230, 230, 230))
        screen.blit(surf, (sidebar_x + 20, y))
        y += 30

    # log title
    pygame.draw.line(
        screen,
        (70, 70, 90),
        (sidebar_x + 10, y + 10),
        (config.SCREEN_WIDTH - 10, y + 10),
        2
    )

    title = font.render("Event Log", True, (255, 220, 120))
    screen.blit(title, (sidebar_x + 20, y + 20))


# =====================================================
# LOGS
# =====================================================

def draw_logs(screen, state, font):

    sidebar_x = config.GRID_SIZE * config.CELL_SIZE

    logs = state.logs[-8:]

    y = config.UI_HEIGHT + 350

    for log in logs:
        surf = font.render(log, True, (200, 200, 210))
        screen.blit(surf, (sidebar_x + 20, y))
        y += 24


# =====================================================
# GAME OVER
# =====================================================

def draw_game_over(screen, font):

    overlay = pygame.Surface(
        (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
    )

    overlay.set_alpha(220)
    overlay.fill((10, 10, 20))

    screen.blit(overlay, (0, 0))

    text = font.render(
        "意识消散，轮回重构",
        True,
        (220, 80, 80)
    )

    screen.blit(
        text,
        (
            config.SCREEN_WIDTH // 2 - text.get_width() // 2,
            config.SCREEN_HEIGHT // 2
        )
    )