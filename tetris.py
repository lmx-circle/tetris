# -*- coding: utf-8 -*-
"""
俄罗斯方块 Tetris —— 新手友好版（约 200 行）

运行前先安装依赖：
    pip install pygame

运行：
    python tetris.py

操作：
    ← →   左右移动
    ↑     旋转
    ↓     加速下落
    空格   直接落到底
    Q     退出
"""
import random
import pygame

# ---------- 1. 常量：整个游戏的基本参数 ----------
CELL = 30            # 每个小格子的边长（像素）
COLS, ROWS = 10, 20  # 游戏区域：宽 10 格、高 20 格（经典俄罗斯方块尺寸）
PANEL = 150          # 右侧信息栏宽度
FPS = 60             # 帧率

# 7 种方块形状，"1" 表示有格子，"0" 表示空
SHAPES = [
    ["1111"],           # I 型
    ["111", "010"],     # T 型
    ["110", "011"],     # S 型
    ["011", "110"],     # Z 型
    ["100", "111"],     # J 型
    ["001", "111"],     # L 型
    ["11", "11"],       # O 型（正方形）
]
COLORS = [
    (0, 240, 240), (160, 0, 240), (0, 240, 0), (240, 0, 0),
    (0, 0, 240), (240, 160, 0), (240, 240, 0),
]
GRAY = (40, 40, 40)
BG = (18, 18, 18)
GRID_LINE = (35, 35, 35)


# ---------- 2. 方块相关函数 ----------
def rotate(shape):
    """顺时针旋转 90 度：把矩阵转置再反转每行"""
    return [list(row) for row in zip(*shape[::-1])]


def new_piece():
    """随机生成一个新方块，出现在顶部中间"""
    idx = random.randrange(len(SHAPES))
    shape = [[int(c) for c in row] for row in SHAPES[idx]]
    return {
        "shape": shape,
        "color": idx,
        "x": COLS // 2 - len(shape[0]) // 2,
        "y": 0,
    }


def valid(board, piece, dx=0, dy=0, shape=None):
    """检查方块在偏移 (dx, dy) 后是否还在合法位置（不出界、不重叠）"""
    shape = shape if shape is not None else piece["shape"]
    for r, row in enumerate(shape):
        for c, v in enumerate(row):
            if not v:
                continue
            x = piece["x"] + dx + c
            y = piece["y"] + dy + r
            if x < 0 or x >= COLS or y >= ROWS:
                return False
            if y >= 0 and board[y][x] >= 0:
                return False
    return True


def merge(board, piece):
    """方块落定后，把它的颜色编号写进棋盘"""
    for r, row in enumerate(piece["shape"]):
        for c, v in enumerate(row):
            if v:
                board[piece["y"] + r][piece["x"] + c] = piece["color"]


def clear_lines(board):
    """删除填满的行并返回删除行数"""
    full = [i for i, row in enumerate(board) if all(v >= 0 for v in row)]
    for i in full:
        del board[i]
        board.insert(0, [-1] * COLS)
    return len(full)


def draw_cell(screen, x, y, color_idx):
    """在屏幕坐标 (x, y) 画一个带边框的彩色格子"""
    rect = pygame.Rect(x * CELL, y * CELL, CELL, CELL)
    pygame.draw.rect(screen, COLORS[color_idx], rect)
    pygame.draw.rect(screen, BG, rect, 1)


# ---------- 3. 主程序 ----------
def main():
    pygame.init()
    screen = pygame.display.set_mode((COLS * CELL + PANEL, ROWS * CELL))
    pygame.display.set_caption("Tetris - 我的第一个 GitHub 项目")
    clock = pygame.time.Clock()
    font_big = pygame.font.SysFont("simhei", 32)
    font_small = pygame.font.SysFont("simhei", 18)

    # board[y][x] 存颜色编号，-1 表示空格
    board = [[-1] * COLS for _ in range(ROWS)]
    piece = new_piece()
    next_piece = new_piece()

    score = 0
    fall_ms = 0        # 距离上次下落的毫秒数
    fall_speed = 500    # 每 500 毫秒自动下落一格（分数越高越快）
    running = True
    game_over = False

    while running:
        # --- 事件处理：键盘输入 ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and not game_over:
                if event.key == pygame.K_LEFT and valid(board, piece, dx=-1):
                    piece["x"] -= 1
                elif event.key == pygame.K_RIGHT and valid(board, piece, dx=1):
                    piece["x"] += 1
                elif event.key == pygame.K_DOWN and valid(board, piece, dy=1):
                    piece["y"] += 1
                elif event.key == pygame.K_UP:
                    rotated = rotate(piece["shape"])
                    if valid(board, piece, shape=rotated):
                        piece["shape"] = rotated
                elif event.key == pygame.K_SPACE:  # 硬降：一路落到底
                    while valid(board, piece, dy=1):
                        piece["y"] += 1
                elif event.key == pygame.K_q:
                    running = False

        if not game_over:
            # --- 自动下落 ---
            fall_ms += clock.get_rawtime()
            if fall_ms >= fall_speed:
                fall_ms = 0
                if valid(board, piece, dy=1):
                    piece["y"] += 1
                else:
                    # 落定了：合并进棋盘、消行、出下一个方块
                    merge(board, piece)
                    lines = clear_lines(board)
                    score += [0, 100, 300, 500, 800][lines]  # 一次消多行得分更高
                    fall_speed = max(100, 500 - score // 1000 * 20)  # 提速
                    piece = next_piece
                    next_piece = new_piece()
                    if not valid(board, piece):  # 新方块一出就重叠 = 游戏结束
                        game_over = True

        # --- 绘制 ---
        screen.fill(BG)
        # 棋盘网格线
        for x in range(COLS + 1):
            pygame.draw.line(screen, GRID_LINE, (x * CELL, 0), (x * CELL, ROWS * CELL))
        for y in range(ROWS + 1):
            pygame.draw.line(screen, GRID_LINE, (0, y * CELL), (COLS * CELL, y * CELL))
        # 已落定的方块
        for y, row in enumerate(board):
            for x, v in enumerate(row):
                if v >= 0:
                    draw_cell(screen, x, y, v)
        # 当前方块
        if not game_over:
            for r, row in enumerate(piece["shape"]):
                for c, v in enumerate(row):
                    if v and piece["y"] + r >= 0:
                        draw_cell(screen, piece["x"] + c, piece["y"] + r, piece["color"])

        # 右侧信息栏
        px = COLS * CELL + 20
        screen.blit(font_big.render(f"得分 {score}", True, (255, 255, 255)), (px, 40))
        screen.blit(font_small.render("下一个：", True, (200, 200, 200)), (px, 100))
        for r, row in enumerate(next_piece["shape"]):
            for c, v in enumerate(row):
                if v:
                    rect = pygame.Rect(px + 10 + c * 24, 130 + r * 24, 24, 24)
                    pygame.draw.rect(screen, COLORS[next_piece["color"]], rect)
                    pygame.draw.rect(screen, BG, rect, 1)
        screen.blit(font_small.render("←→ 移动 ↑ 旋转", True, (200, 200, 200)), (px, 260))
        screen.blit(font_small.render("↓ 加速 空格 直落", True, (200, 200, 200)), (px, 290))
        screen.blit(font_small.render("Q 退出", True, (200, 200, 200)), (px, 320))
        if game_over:
            screen.blit(font_big.render("游戏结束！", True, (240, 80, 80)), (px, 400))
            screen.blit(font_small.render("关闭窗口重开", True, (200, 200, 200)), (px, 440))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
