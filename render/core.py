import pygame
import config
import math

# =====================================================
# CRT 终端美学 — 冷蓝青单色调 · 无暖色 · 直角边框
# =====================================================

# ── 颜色别名 (从 config 引入) ──
C_BG        = config.CRT_PANEL_BG
C_CYAN      = config.CRT_CYAN
C_CYAN_DIM  = config.CRT_CYAN_DIM
C_BLUE      = config.CRT_BLUE
C_GRID      = config.COLOR_GRID
C_BORDER    = config.CRT_BORDER
C_TEXT      = config.CRT_TEXT
C_TEXT_DIM  = config.CRT_TEXT_DIM
C_PANEL_BG  = config.CRT_PANEL_BG
C_HEADER_BG = config.CRT_HEADER_BG
C_DIVIDER   = config.CRT_DIVIDER
C_WARN      = config.CRT_WARN
C_MAP_BG    = (8, 12, 22)

# ── 扫描线缓存 ──
_scanline_cache = None


def _get_scanlines(w, h):
    global _scanline_cache
    if _scanline_cache is None or _scanline_cache.get_size() != (w, h):
        _scanline_cache = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(0, h, 3):
            _scanline_cache.fill((0, 0, 0, 22), (0, y, w, 1))
    return _scanline_cache


def _section_header(screen, font, x, y, text):
    """终端风格: [ SECTION ]"""
    surf = font.render(f"[ {text} ]", True, C_CYAN)
    screen.blit(surf, (x, y))


def _divider(screen, x1, x2, y):
    """水平分割线"""
    pygame.draw.line(screen, C_DIVIDER, (x1, y), (x2, y), 1)


def _draw_message_bar(screen, state, font):
    """屏幕底部 CRT 看板：回响文本，自动换行，随 timer 淡出"""
    t = state.message_timer / 45.0
    alpha = int(200 * t)
    msg = state.current_message or ""

    # 换行
    max_w = config.SCREEN_WIDTH - 40
    lines = _wrap_line(msg, font, max_w)

    line_h = 22
    pad = 14
    bar_h = len(lines) * line_h + pad * 2
    bar_y = config.SCREEN_HEIGHT - bar_h

    # 半透明 CRT 看板背景
    bar = pygame.Surface((config.SCREEN_WIDTH, bar_h), pygame.SRCALPHA)
    bar.fill((*C_PANEL_BG, 235))
    # 顶部青色分隔线
    bar.fill((*C_CYAN, alpha // 4), (0, 0, config.SCREEN_WIDTH, 2))
    screen.blit(bar, (0, bar_y))

    # 逐行渲染
    for i, line in enumerate(lines):
        surf = font.render(line, True, (*C_CYAN, alpha))
        screen.blit(surf, (pad, bar_y + pad + i * line_h))


# =====================================================
# 拾取动画系统
# =====================================================
_animations = []
_ANIM_DURATION = 18  # 帧

_EVENT_TEXT = {
    "get_weapon": "+武",
    "pickup_echo": "+忆",
}


def _trigger_anim(grid_x, grid_y, event_type):
    """在格子位置触发拾取动画"""
    text = _EVENT_TEXT.get(event_type, "")
    _animations.append({
        "x": grid_x, "y": grid_y,
        "frame": 0,
        "text": text,
    })


def _draw_animations(screen):
    """绘制并更新所有动画，移除已完成的"""
    global _animations
    alive = []
    offset_x = 0
    offset_y = config.UI_HEIGHT
    cs = config.CELL_SIZE

    for a in _animations:
        a["frame"] += 1
        t = a["frame"] / _ANIM_DURATION
        if t >= 1.0:
            continue

        cx = offset_x + a["x"] * cs + cs // 2
        cy = offset_y + a["y"] * cs + cs // 2

        # ── 扩散光环 ──
        radius = int(cs * 0.7 * t)
        alpha = int(180 * (1 - t))
        ring = pygame.Surface((cs, cs), pygame.SRCALPHA)
        pygame.draw.circle(
            ring, (*C_CYAN, alpha),
            (cs // 2, cs // 2), radius, 2
        )
        pygame.draw.circle(
            ring, (*C_CYAN, alpha // 2),
            (cs // 2, cs // 2), max(radius - 3, 0), 0
        )
        screen.blit(ring, (cx - cs // 2, cy - cs // 2))

        # ── 浮动文字 ──
        if a["text"]:
            font = pygame.font.Font(None, 22)
            txt = font.render(a["text"], True, C_CYAN)
            txt.set_alpha(alpha)
            rise = int(-16 * t)
            screen.blit(txt, (cx - txt.get_width() // 2, cy - 10 + rise))

        alive.append(a)

    _animations = alive


# =====================================================
# 平滑移动 + 呼吸动画
# =====================================================
_disp_A = None   # 玩家 A 显示位置 [x_px, y_px]
_disp_B = None
_frame = 0
_LERP = 0.35     # 每帧插值系数


def _grid_to_px(gx, gy):
    """格子坐标 → 左上角像素坐标"""
    return (gx * config.CELL_SIZE, config.UI_HEIGHT + gy * config.CELL_SIZE)


def _update_smooth(state):
    global _disp_A, _disp_B, _frame
    _frame += 1

    tx_a, ty_a = _grid_to_px(state.player_pos[0], state.player_pos[1])

    # 初始化 / 下潜时瞬移
    if _disp_A is None or state.last_event == "descend":
        _disp_A = [float(tx_a), float(ty_a)]
        _disp_B = [float(_grid_to_px(state.player_B_pos[0], state.player_B_pos[1])[0]),
                   float(_grid_to_px(state.player_B_pos[0], state.player_B_pos[1])[1])]
        return

    # A → 目标 插值
    _disp_A[0] += (tx_a - _disp_A[0]) * _LERP
    _disp_A[1] += (ty_a - _disp_A[1]) * _LERP

    # B → 目标 插值
    if state.two_player:
        tx_b, ty_b = _grid_to_px(state.player_B_pos[0], state.player_B_pos[1])
        _disp_B[0] += (tx_b - _disp_B[0]) * _LERP
        _disp_B[1] += (ty_b - _disp_B[1]) * _LERP


# =====================================================
# UI 主入口
# =====================================================
def render(screen, state, font, game_over_font, sprites):

    screen.fill(config.COLOR_BG)

    # ── 平滑移动更新 ──
    _update_smooth(state)

    # ── 检测拾取事件，触发动画 ──
    if state.last_event in _EVENT_TEXT:
        _trigger_anim(state.player_pos[0], state.player_pos[1], state.last_event)
    if state.two_player and state.last_event_B in _EVENT_TEXT:
        _trigger_anim(state.player_B_pos[0], state.player_B_pos[1], state.last_event_B)
    # 下潜时清空动画
    if state.last_event == "descend":
        _animations.clear()

    draw_header(screen, state, font)
    draw_map(screen, state, sprites)

    # 在地图上方绘制动画
    _draw_animations(screen)

    # ── 回响消息条 ──
    if state.message_timer > 0:
        _draw_message_bar(screen, state, font)
        state.message_timer -= 1

    draw_sidebar(screen, state, font)
    draw_logs(screen, state, font)

    # CRT 扫描线叠加
    scanlines = _get_scanlines(config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
    screen.blit(scanlines, (0, 0))

    if state.player_hp <= 0:
        draw_game_over(screen, game_over_font, state)


# =====================================================
# Header — 终端标题栏
# =====================================================
def draw_header(screen, state, font):

    h = config.UI_HEIGHT
    w = config.SCREEN_WIDTH

    pygame.draw.rect(screen, C_HEADER_BG, (0, 0, w, h))

    # 双线底部边框
    pygame.draw.line(screen, C_CYAN_DIM, (0, h - 2), (w, h - 2), 1)
    pygame.draw.line(screen, C_CYAN, (0, h), (w, h), 1)

    # 标题
    title = font.render("[ ECHOES // FLOATING IN SUMMER ]", True, C_CYAN)
    screen.blit(title, (20, 18))

    # 右侧: 层数/天数
    status_text = f"DEPTH:{state.depth:02d}  DAY:{state.day:02d}"
    status = font.render(status_text, True, C_TEXT_DIM)
    screen.blit(status, (w - status.get_width() - 25, 18))


# =====================================================
# MAP — 扫描器显示区
# =====================================================
def draw_map(screen, state, sprites):

    offset_x = 0
    offset_y = config.UI_HEIGHT
    map_w = config.GRID_SIZE * config.CELL_SIZE
    map_h = config.GRID_SIZE * config.CELL_SIZE

    # 地图区域背景
    pygame.draw.rect(screen, C_MAP_BG, (offset_x, offset_y, map_w, map_h))

    # 地板纹理
    floor_tile = sprites.get("floor")
    if floor_tile:
        for tx in range(config.GRID_SIZE):
            for ty in range(config.GRID_SIZE):
                screen.blit(
                    floor_tile,
                    (offset_x + tx * config.CELL_SIZE,
                     offset_y + ty * config.CELL_SIZE)
                )

    # 网格线
    for x in range(config.GRID_SIZE):
        for y in range(config.GRID_SIZE):
            rect = pygame.Rect(
                offset_x + x * config.CELL_SIZE,
                offset_y + y * config.CELL_SIZE,
                config.CELL_SIZE,
                config.CELL_SIZE
            )
            pygame.draw.rect(screen, C_GRID, rect, 1)

    # 地图外框
    pygame.draw.rect(screen, C_CYAN_DIM,
                     (offset_x, offset_y, map_w, map_h), 2)

    # 出口
    ex, ey = state.exit_pos
    screen.blit(
        sprites.get("exit"),
        (offset_x + ex * config.CELL_SIZE, offset_y + ey * config.CELL_SIZE)
    )

    # 武器
    for w in state.weapons:
        x, y = w["pos"]
        screen.blit(
            sprites.get("weapon"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # 回响碎片 (ground_items)
    for item in state.ground_items:
        x, y = item["pos"]
        screen.blit(
            sprites.get("echo"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # 怪物
    for e in state.enemies:
        x, y = e["pos"]
        screen.blit(
            sprites.get("enemy"),
            (offset_x + x * config.CELL_SIZE, offset_y + y * config.CELL_SIZE)
        )

    # 玩家 A — 平滑 + 呼吸
    if _disp_A is not None:
        bob = math.sin(_frame * 0.12) * 1.5
        screen.blit(
            sprites.get("player"),
            (_disp_A[0], _disp_A[1] + bob)
        )

    # 玩家 B — 平滑 + 呼吸，半透明
    if state.two_player and _disp_B is not None:
        bob_b = math.sin(_frame * 0.12 + 1.8) * 1.5
        b_sprite = sprites.get("player").copy()
        b_sprite.set_alpha(160)
        screen.blit(
            b_sprite,
            (_disp_B[0], _disp_B[1] + bob_b)
        )
        # B 标签
        label = pygame.font.Font(None, 20).render("B", True, C_BLUE)
        screen.blit(
            label,
            (_disp_B[0] + config.CELL_SIZE - 16,
             _disp_B[1] + bob_b + 2)
        )


# =====================================================
# SIDEBAR — 数据终端面板
# =====================================================
def draw_sidebar(screen, state, font):

    sidebar_x = config.GRID_SIZE * config.CELL_SIZE
    panel_w = config.SIDEBAR_WIDTH
    panel_h = config.GRID_SIZE * config.CELL_SIZE
    panel_y = config.UI_HEIGHT

    # 面板背景
    pygame.draw.rect(screen, C_PANEL_BG,
                     (sidebar_x, panel_y, panel_w, panel_h))

    # 面板边框 — 直角，双线
    pygame.draw.rect(screen, C_CYAN_DIM,
                     (sidebar_x, panel_y, panel_w, panel_h), 2)
    # 左边界加粗（分隔地图）
    pygame.draw.line(screen, C_CYAN,
                     (sidebar_x, panel_y),
                     (sidebar_x, panel_y + panel_h), 2)

    y = panel_y + 16

    # ── STATUS ──
    _section_header(screen, font, sidebar_x + 12, y, "STATUS")
    y += 28

    # A 状态行
    a_color = C_WARN if state.player_hp <= 30 else C_TEXT
    line_a = (
        f"A  HP:{state.player_hp:03d}  "
        f"ATK:{10 + state.weapon_bonus:02d}  "
        f"STEP:{state.left_steps:03d}"
    )
    screen.blit(font.render(line_a, True, a_color), (sidebar_x + 18, y))
    y += 22

    # B 状态行
    if state.two_player:
        b_color = C_WARN if state.player_B_hp <= 30 else C_TEXT_DIM
        line_b = (
            f"B  HP:{state.player_B_hp:03d}  "
            f"ATK:{10 + state.player_B_weapon_bonus:02d}  "
            f"STEP:{state.player_B_left_steps:03d}"
        )
        screen.blit(font.render(line_b, True, b_color), (sidebar_x + 18, y))
        y += 22

    y += 6
    _divider(screen, sidebar_x + 12, sidebar_x + panel_w - 12, y)
    y += 12

    # ── WORLD ──
    _section_header(screen, font, sidebar_x + 12, y, "WORLD")
    y += 28

    world_lines = [
        f"DAY: {state.day:02d}     DEPTH: {state.depth:02d}",
        f"ENEMIES: {len(state.enemies):02d}   WEAPONS: {len(state.weapons):02d}",
        f"ECHO A: {len(state.collected_echoes):02d}   "
        f"ECHO B: {len(state.player_B_collected_echoes):02d}",
    ]
    for line in world_lines:
        screen.blit(font.render(line, True, C_TEXT_DIM), (sidebar_x + 18, y))
        y += 22

    y += 6
    _divider(screen, sidebar_x + 12, sidebar_x + panel_w - 12, y)
    y += 12

    # ── EVENT LOG ──
    _section_header(screen, font, sidebar_x + 12, y, "EVENT LOG")
    # 日志内容由 draw_logs() 在下方绘制


# =====================================================
# LOGS — 控制台输出（自动换行）
# =====================================================

def _wrap_line(text, font, max_width):
    """按像素宽度将文本拆成多行"""
    lines = []
    current = ""
    for ch in text:
        test = current + ch
        if font.render(test, True, (0, 0, 0)).get_width() > max_width:
            if current:
                lines.append(current)
            current = ch
        else:
            current = test
    if current:
        lines.append(current)
    return lines if lines else [text]


def draw_logs(screen, state, font):

    sidebar_x = config.GRID_SIZE * config.CELL_SIZE
    max_width = config.SIDEBAR_WIDTH - 40
    line_h = 22

    # 可用垂直空间
    top = config.UI_HEIGHT + 345
    bottom = config.SCREEN_HEIGHT - 12
    max_lines = (bottom - top) // line_h

    # 从最新日志往前，换行后取最后 max_lines 行
    wrapped = []
    for log in reversed(state.logs):
        parts = _wrap_line(f"> {log}", font, max_width)
        wrapped = parts + wrapped
        if len(wrapped) >= max_lines:
            break

    wrapped = wrapped[-max_lines:]

    y = top
    for line in wrapped:
        surf = font.render(line, True, C_TEXT_DIM)
        screen.blit(surf, (sidebar_x + 18, y))
        y += line_h


# =====================================================
# GAME OVER — 系统终止画面
# =====================================================
def draw_game_over(screen, font, state):

    from game.state import get_ending_text

    overlay = pygame.Surface(
        (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
    )
    overlay.set_alpha(230)
    overlay.fill((8, 10, 18))
    screen.blit(overlay, (0, 0))

    # 主消息
    text = font.render(
        "// 意识消散，轮回重构 //",
        True,
        C_CYAN
    )
    screen.blit(
        text,
        (
            config.SCREEN_WIDTH // 2 - text.get_width() // 2,
            config.SCREEN_HEIGHT // 2 - 60
        )
    )

    # 结局文案
    ending = get_ending_text(state)
    ending_lines = ending.split("\n")
    for i, line in enumerate(ending_lines):
        surf = font.render(line, True, C_TEXT)
        screen.blit(
            surf,
            (
                config.SCREEN_WIDTH // 2 - surf.get_width() // 2,
                config.SCREEN_HEIGHT // 2 - 10 + i * 26
            )
        )

    # 副标题
    sub_font = pygame.font.Font(None, 22)
    sub = sub_font.render("[ SYSTEM HALT ]", True, C_CYAN_DIM)
    screen.blit(
        sub,
        (
            config.SCREEN_WIDTH // 2 - sub.get_width() // 2,
            config.SCREEN_HEIGHT // 2 + 50
        )
    )
