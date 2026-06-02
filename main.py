# === 启动游戏，游戏循环 ===
import pygame
import config
import sys
from game import GameState

#窗口大小是算出来的
screen_width = config.GRID_SIZE * config.CELL_SIZE
screen_height = config.GRID_SIZE * config.CELL_SIZE

# Initial setup
pygame.init()
screen = pygame.display.set_mode((screen_width,screen_height))
pygame.display.set_caption("Echoes _ floating in Summer")
clock = pygame.time.Clock()
running = True

#用state来存储游戏数据
state = GameState()

#Game Loop:
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            #图形中的一些逻辑，左上角为原点
            # 修改 state 里的数据 (注意 player_pos[0] 是 x, player_pos[1] 是 y)
            if event.key == pygame.K_w or event.key == pygame.K_UP:
                state.move_player(0,-1)
            elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                state.move_player(0,1)
            elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                state.move_player(-1,0)
            elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                state.move_player(1,0)
    # --- B. 状态更新 (当前只有移动，已在事件中处理，未来这里会放 AI 逻辑) ---

    # --- C. 渲染绘制 (把数据变成画面) ---
    #1.铺底色
    screen.fill(config.COLOR_BG)
    
    #2.画格子
    for x in range(config.GRID_SIZE):
        for y in range(config.GRID_SIZE):
            rect = pygame.Rect(x * config.CELL_SIZE, 
                               y * config.CELL_SIZE, 
                               config.CELL_SIZE, 
                               config.CELL_SIZE)
            pygame.draw.rect(screen, config.COLOR_GRID, rect,1)
    #3.画出口
    exit_rect = pygame.Rect(state.exit_pos[0]*config.CELL_SIZE,
                            state.exit_pos[1]*config.CELL_SIZE,
                            config.CELL_SIZE,
                            config.CELL_SIZE)
    pygame.draw.rect(screen, config.COLOR_EXIT, exit_rect)
    #4.画武器
    for weapon in state.weapon:
        w_x = weapon['pos'][0]
        w_y = weapon['pos'][1]
        weapon_rect = pygame.Rect(w_x*config.CELL_SIZE,
                                  w_y*config.CELL_SIZE,
                                  config.CELL_SIZE,
                                  config.CELL_SIZE)
        pygame.draw.rect(screen, config.COLOR_WEAPON, weapon_rect)
        
    #5.画怪物
    for enemy in state.enemies:
        e_x = enemy['pos'][0]
        e_y = enemy['pos'][1]
        enemy_rect = pygame.Rect(e_x*config.CELL_SIZE,
                                 e_y*config.CELL_SIZE,
                                 config.CELL_SIZE,
                                 config.CELL_SIZE)
        pygame.draw.rect(screen, config.COLOR_ENEMY, enemy_rect)
        
    #画玩家 -----一定要放到最后，这样才能实现覆盖
    player_rect = pygame.Rect(state.player_pos[0] * config.CELL_SIZE, 
                              state.player_pos[1] * config.CELL_SIZE, 
                              config.CELL_SIZE, 
                              config.CELL_SIZE)
    pygame.draw.rect(screen, config.COLOR_PLAYER, player_rect)

    pygame.display.flip()
    clock.tick(config.FPS)

pygame.quit()
sys.exit()
    

