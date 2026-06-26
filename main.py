# === 启动游戏，游戏循环 ===
import pygame
import config
import sys
from game import GameState
from render import render

# ================= 1. 初始化与空间映射 =================
pygame.init()

UI_HEIGHT = 60  # 顶部专属看板的高度（像素）
screen_width = config.GRID_SIZE * config.CELL_SIZE
screen_height = config.GRID_SIZE * config.CELL_SIZE + UI_HEIGHT  # 总高度加上看板高度

screen = pygame.display.set_mode((screen_width, screen_height))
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

    # --- C. 渲染绘制 ---
    # 1. 铺底色
    screen.fill(config.COLOR_BG)
    
    # 2. 绘制顶部文字看板 (UI Dashboard)
    # 把抽象的数字映射为直观的文本
    hp_text = f"血量: {state.player_hp}/{config.PLAYER_HP}"
    day_text = f"第 {state.day} 天 (深度: {state.depth}F)"
    steps_text = f"剩余步数: {state.left_steps}"
    atk_text = f"攻击力: {10 + state.weapon_bonus}"

    # 将文本转化为可以在 Pygame 中贴图的 Surface
    hp_surface = font.render(hp_text, True, (240, 100, 100) if state.player_hp < 30 else (255, 255, 255))
    day_surface = font.render(day_text, True, (130, 180, 255))
    steps_surface = font.render(steps_text, True, (255, 210, 80))
    atk_surface = font.render(atk_text, True, (100, 220, 150))

    # 使用 blit 将文字贴到顶部的专属安全区域内
    screen.blit(day_surface, (20, 18))
    screen.blit(hp_surface, (240, 18))
    screen.blit(steps_surface, (420, 18))
    screen.blit(atk_surface, (620, 18))

    # 画一条边界分割线，把 UI 区域与底下的游戏地图彻底切开
    pygame.draw.line(screen, (50, 50, 70), (0, UI_HEIGHT), (screen_width, UI_HEIGHT), 2)

    # 3. 画格子 (注意：为了不遮挡文字，底下的 Y 坐标全部加上了 UI_HEIGHT)
    for x in range(config.GRID_SIZE):
        for y in range(config.GRID_SIZE):
            rect = pygame.Rect(x * config.CELL_SIZE, 
                               y * config.CELL_SIZE + UI_HEIGHT, 
                               config.CELL_SIZE, 
                               config.CELL_SIZE)
            pygame.draw.rect(screen, config.COLOR_GRID, rect, 1)
            
    # 4. 画出口
    exit_rect = pygame.Rect(state.exit_pos[0] * config.CELL_SIZE,
                            state.exit_pos[1] * config.CELL_SIZE + UI_HEIGHT,
                            config.CELL_SIZE,
                            config.CELL_SIZE)
    pygame.draw.rect(screen, config.COLOR_EXIT, exit_rect)
    
    # 5. 画武器
    for weapon in state.weapons:
        w_x = weapon['pos'][0]
        w_y = weapon['pos'][1]
        weapon_rect = pygame.Rect(w_x * config.CELL_SIZE,
                                  w_y * config.CELL_SIZE + UI_HEIGHT,
                                  config.CELL_SIZE,
                                  config.CELL_SIZE)
        pygame.draw.rect(screen, config.COLOR_WEAPON, weapon_rect)
        
    # 6. 画怪物
    for enemy in state.enemies:
        e_x = enemy['pos'][0]
        e_y = enemy['pos'][1]
        enemy_rect = pygame.Rect(e_x * config.CELL_SIZE,
                                 e_y * config.CELL_SIZE + UI_HEIGHT,
                                 config.CELL_SIZE,
                                 config.CELL_SIZE)
        pygame.draw.rect(screen, config.COLOR_ENEMY, enemy_rect)
        
    # 7. 画玩家 (一定要放到最后，实现最高层级的视觉覆盖)
    player_rect = pygame.Rect(state.player_pos[0] * config.CELL_SIZE, 
                              state.player_pos[1] * config.CELL_SIZE + UI_HEIGHT, 
                              config.CELL_SIZE, 
                              config.CELL_SIZE)
    pygame.draw.rect(screen, config.COLOR_PLAYER, player_rect)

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