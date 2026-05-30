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
            if (event.key == pygame.K_w or event.key == pygame.K_UP) and state.player_pos[1]>0:
                state.player_pos[1]-=1
            elif (event.key == pygame.K_s or event.key == pygame.K_DOWN) and state.player_pos[1]<config.GRID_SIZE-1:
                state.player_pos[1]+=1
            elif (event.key == pygame.K_a or event.key == pygame.K_LEFT) and state.player_pos[0]>0:
                state.player_pos[0]-=1
            elif (event.key == pygame.K_d or event.key == pygame.K_RIGHT) and state.player_pos[0]<config.GRID_SIZE-1:
                state.player_pos[0]+=1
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

    #3.画玩家
    player_rect = pygame.Rect(state.player_pos[0] * config.CELL_SIZE, 
                              state.player_pos[1] * config.CELL_SIZE, 
                              config.CELL_SIZE, 
                              config.CELL_SIZE)
    pygame.draw.rect(screen, config.COLOR_PLAYER, player_rect)

    pygame.display.flip()
    clock.tick(config.FPS)

pygame.quit()
sys.exit()
    

