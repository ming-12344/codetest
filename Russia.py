import pygame
import random

# 初始化 Pygame
pygame.init()

# 基础参数
CELL_SIZE = 30
COLS = 10
ROWS = 20
PLAY_WIDTH = COLS * CELL_SIZE
PLAY_HEIGHT = ROWS * CELL_SIZE

# 额外预留区域显示分数、操作提示、下一个方块
SIDE_PANEL = 180
WIDTH = PLAY_WIDTH + SIDE_PANEL
HEIGHT = PLAY_HEIGHT

# 颜色
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
WHITE = (255, 255, 255)

COLORS = [
    (0, 255, 255),   # I
    (0, 0, 255),     # J
    (255, 165, 0),   # L
    (255, 255, 0),   # O
    (0, 255, 0),     # S
    (128, 0, 128),   # T
    (255, 0, 0)      # Z
]

# 七种标准方块
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 0, 0],
     [1, 1, 1]],     # J
    [[0, 0, 1],
     [1, 1, 1]],     # L
    [[1, 1],
     [1, 1]],        # O
    [[0, 1, 1],
     [1, 1, 0]],     # S
    [[0, 1, 0],
     [1, 1, 1]],     # T
    [[1, 1, 0],
     [0, 1, 1]]      # Z
]

# 旋转函数
def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]

# 方块类
class Tetromino:
    def __init__(self, x, y, shape, color):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = color

    def image(self):
        return self.shape

    def rotate(self):
        self.shape = rotate(self.shape)

# 检查是否有效位置
def valid_space(shape, grid, offset):
    off_x, off_y = offset
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell:
                new_x = x + off_x
                new_y = y + off_y
                if new_x < 0 or new_x >= COLS or new_y >= ROWS:
                    return False
                if new_y >= 0 and grid[new_y][new_x] != BLACK:
                    return False
    return True

# 消除满行
def clear_rows(grid):
    full_rows = [i for i, row in enumerate(grid) if BLACK not in row]
    for i in full_rows:
        del grid[i]
        grid.insert(0, [BLACK for _ in range(COLS)])
    return len(full_rows)

# 创建网格
def create_grid(locked_positions={}):
    grid = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
    for (x, y), color in locked_positions.items():
        grid[y][x] = color
    return grid

# 绘制下一个方块
def draw_next_piece(screen, piece):
    font = pygame.font.SysFont("Arial", 24)
    label = font.render("Next:", True, WHITE)
    screen.blit(label, (PLAY_WIDTH + 20, 50))

    shape = piece.image()
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell:
                pygame.draw.rect(screen, piece.color,
                                 (PLAY_WIDTH + 40 + x * CELL_SIZE // 2,
                                  90 + y * CELL_SIZE // 2,
                                  CELL_SIZE // 2, CELL_SIZE // 2))

# 绘制操作说明
def draw_controls(screen):
    font = pygame.font.SysFont("Arial", 18)
    controls = [
        "Controls:",
        "← → : Move",
        "↑ : Rotate",
        "↓ : Soft Drop",
        "Space : Hard Drop",
        "Q : Quit",
        "R : Restart (on Game Over)"
    ]
    y_offset = 200
    for line in controls:
        label = font.render(line, True, WHITE)
        screen.blit(label, (PLAY_WIDTH + 20, y_offset))
        y_offset += 25

# 主游戏函数
def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("俄罗斯方块")

    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.5
    current_piece = Tetromino(3, 0, random.choice(SHAPES), random.choice(COLORS))
    next_piece = Tetromino(3, 0, random.choice(SHAPES), random.choice(COLORS))
    locked_positions = {}
    grid = create_grid(locked_positions)
    running = True
    score = 0

    while running:
        grid = create_grid(locked_positions)
        fall_time += clock.get_rawtime()
        clock.tick()

        # 方块下落
        if fall_time / 1000 >= fall_speed:
            fall_time = 0
            current_piece.y += 1
            if not valid_space(current_piece.image(), grid, (current_piece.x, current_piece.y)):
                current_piece.y -= 1
                for y, row in enumerate(current_piece.image()):
                    for x, cell in enumerate(row):
                        if cell:
                            locked_positions[(current_piece.x + x, current_piece.y + y)] = current_piece.color
                current_piece = next_piece
                next_piece = Tetromino(3, 0, random.choice(SHAPES), random.choice(COLORS))
                cleared = clear_rows(grid)
                score += cleared * 100

        # 事件处理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    if valid_space(current_piece.image(), grid, (current_piece.x - 1, current_piece.y)):
                        current_piece.x -= 1
                elif event.key == pygame.K_RIGHT:
                    if valid_space(current_piece.image(), grid, (current_piece.x + 1, current_piece.y)):
                        current_piece.x += 1
                elif event.key == pygame.K_DOWN:
                    if valid_space(current_piece.image(), grid, (current_piece.x, current_piece.y + 1)):
                        current_piece.y += 1
                elif event.key == pygame.K_UP:
                    rotated = rotate(current_piece.image())
                    if valid_space(rotated, grid, (current_piece.x, current_piece.y)):
                        current_piece.rotate()
                elif event.key == pygame.K_SPACE:  # 硬降
                    while valid_space(current_piece.image(), grid, (current_piece.x, current_piece.y + 1)):
                        current_piece.y += 1
                    # 固定方块
                    for y, row in enumerate(current_piece.image()):
                        for x, cell in enumerate(row):
                            if cell:
                                locked_positions[(current_piece.x + x, current_piece.y + y)] = current_piece.color
                    current_piece = next_piece
                    next_piece = Tetromino(3, 0, random.choice(SHAPES), random.choice(COLORS))
                    cleared = clear_rows(grid)
                    score += cleared * 100

        # 检查游戏结束
        for x, y in locked_positions.keys():
            if y < 1:
                running = False

        # 绘制游戏
        screen.fill(BLACK)

        # 绘制已落下方块
        for y in range(ROWS):
            for x in range(COLS):
                if grid[y][x] != BLACK:
                    pygame.draw.rect(screen, grid[y][x],
                                     (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

        # 绘制当前活动方块
        for y, row in enumerate(current_piece.image()):
            for x, cell in enumerate(row):
                if cell:
                    pygame.draw.rect(screen, current_piece.color,
                                     (current_piece.x * CELL_SIZE + x * CELL_SIZE,
                                      current_piece.y * CELL_SIZE + y * CELL_SIZE,
                                      CELL_SIZE, CELL_SIZE))

        # 绘制网格线
        for i in range(ROWS):
            pygame.draw.line(screen, GRAY, (0, i * CELL_SIZE), (PLAY_WIDTH, i * CELL_SIZE))
        for j in range(COLS):
            pygame.draw.line(screen, GRAY, (j * CELL_SIZE, 0), (j * CELL_SIZE, PLAY_HEIGHT))

        # 显示分数
        font = pygame.font.SysFont("Arial", 24)
        label = font.render(f"Score: {score}", True, WHITE)
        screen.blit(label, (PLAY_WIDTH + 20, 20))

        # 显示下一个方块
        draw_next_piece(screen, next_piece)

        # 显示操作说明
        draw_controls(screen)

        pygame.display.update()

    # 游戏结束菜单
    game_over(screen, score)

# 游戏结束画面 + 重新开始选项
def game_over(screen, score):
    font = pygame.font.SysFont("Arial", 36)
    small_font = pygame.font.SysFont("Arial", 24)

    waiting = True
    while waiting:
        screen.fill(BLACK)
        label1 = font.render("Game Over", True, WHITE)
        label2 = small_font.render(f"Your Score: {score}", True, WHITE)
        label3 = small_font.render("Press R to Restart, Q to Quit", True, WHITE)

        screen.blit(label1, (WIDTH // 2 - label1.get_width() // 2, HEIGHT // 2 - 60))
        screen.blit(label2, (WIDTH // 2 - label2.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(label3, (WIDTH // 2 - label3.get_width() // 2, HEIGHT // 2 + 20))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                waiting = False
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    waiting = False
                    pygame.quit()
                    return
                if event.key == pygame.K_r:
                    waiting = False
                    main()  # 重新开始游戏

if __name__ == "__main__":
    main()
