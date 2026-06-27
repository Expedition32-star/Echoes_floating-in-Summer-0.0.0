# === 启动游戏，游戏循环 ===
import pygame
import config
import sys
from game import GameState
import render

# ================= 1. 初始化与空间映射 =================
pygame.init()

UI_HEIGHT = 60  # 顶部专属看板的高度（像素）
screen = pygame.display.set_mode(
    (
        config.SCREEN_WIDTH,
        config.SCREEN_HEIGHT
    )
)

#screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Echoes _ floating in Summer")
clock = pygame.time.Clock()
running = True

# 用 state 来存储游戏数据
state = GameState()

# 初始化系统内置字体（自动匹配系统，大号用于游戏结束，小号用于数据面板）
font = pygame.font.Font("font.ttf", 22)
game_over_font = pygame.font.Font("font.ttf", 42)

# Game Loop:
while running:
    # --- A. 事件处理 ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            # 只有在玩家活着且步数没完的时候才可以控制移动
            if state.player_hp > 0 and state.left_steps > 0:
                if event.key == pygame.K_w or event.key == pygame.K_UP:
                    state.move_player(0, -1)
                elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                    state.move_player(0, 1)
                elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                    state.move_player(-1, 0)
                elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                    state.move_player(1, 0)

    # --- B. 状态检查 (步数耗尽自动结算判定) ---
    if state.left_steps <= 0 and state.player_hp > 0:
        state.player_hp = 0
        print("⌛ 时间流逝，步数耗尽，你在迷雾中迷失了...")
    #-------- C.UI ---------
    render.render(
        screen,
        state,
        font,
        game_over_font
        )
    pygame.display.flip()
    clock.tick(config.FPS)


    #游戏日志相关
    for i, message in enumerate(state.logs):
        log_surface = font.render(message, True,(200,200,210))
        screen.blit(log_surface, (20, screen_height - 90 + i *25))
    # 8. 死亡黑幕视觉包装
    if state.player_hp <= 0:
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(220)  # 半透明遮罩
        overlay.fill((12, 12, 24))
        screen.blit(overlay, (0, 0))
        
        over_surface = game_over_font.render("意识消散，轮回重构", True, (220, 80, 80))
        screen.blit(over_surface, (screen_width // 2 - over_surface.get_width() // 2, screen_height // 2 - 20))

    pygame.display.flip()
    clock.tick(config.FPS)

pygame.quit()
sys.exit()