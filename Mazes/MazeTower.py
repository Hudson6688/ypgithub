import os
import random
import json
import sys

TOTAL_LEVELS = 99
CHECKPOINT_INTERVAL = 10
SAVE_FILE = 'maze_tower_checkpoint.json'

def load_checkpoint():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE) as f:
                data = json.load(f)
                return int(data.get('level', 1))
        except Exception:
            pass
    return 1

def save_checkpoint(level):
    with open(SAVE_FILE, 'w') as f:
        json.dump({'level': level}, f)

def maze_size(level):
    return min(10 + level // 2, 60)

def generate_maze(size, hidden_goal):
    width = height = size * 2 + 1
    grid = [['#'] * width for _ in range(height)]
    start = (1, 1)
    grid[start[1]][start[0]] = ' '
    stack = [start]
    while stack:
        x, y = stack[-1]
        neighbors = []
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            nx, ny = x + dx, y + dy
            if 0 < nx < width and 0 < ny < height and grid[ny][nx] == '#':
                neighbors.append((nx, ny, dx // 2, dy // 2))
        if neighbors:
            nx, ny, wx, wy = random.choice(neighbors)
            grid[ny][nx] = ' '
            grid[y + wy][x + wx] = ' '
            stack.append((nx, ny))
        else:
            stack.pop()
    if hidden_goal:
        while True:
            gx = random.randrange(1, width, 2)
            gy = random.randrange(1, height, 2)
            if (gx, gy) != start and grid[gy][gx] == ' ':
                goal = (gx, gy)
                break
    else:
        goal = (width - 2, height - 2)
    return grid, start, goal

def draw(grid, player, goal, reveal_goal):
    os.system('cls' if os.name == 'nt' else 'clear')
    for y, row in enumerate(grid):
        line = ''
        for x, ch in enumerate(row):
            if (x, y) == player:
                line += 'P'
            elif (x, y) == goal and reveal_goal:
                line += 'G'
            else:
                line += ch
        print(line)

def play_level(level):
    size = maze_size(level)
    hidden_goal = level > 70
    grid, start, goal = generate_maze(size, hidden_goal)
    player = list(start)
    while True:
        draw(grid, tuple(player), goal, reveal_goal=not hidden_goal)
        move = input('Move (WASD, Q to quit): ').lower()
        if move == 'q':
            sys.exit(0)
        dx = dy = 0
        if move == 'w':
            dy = -1
        elif move == 's':
            dy = 1
        elif move == 'a':
            dx = -1
        elif move == 'd':
            dx = 1
        nx, ny = player[0] + dx, player[1] + dy
        if 0 <= ny < len(grid) and 0 <= nx < len(grid[0]) and (grid[ny][nx] == ' ' or (nx, ny) == goal):
            player[0], player[1] = nx, ny
        if (player[0], player[1]) == goal:
            draw(grid, tuple(player), goal, True)
            print(f'Level {level} complete!')
            input('Press Enter to continue...')
            return

def main():
    print('Maze Tower - 99 level ASCII maze adventure')
    start_level = load_checkpoint()
    choice = input(f'Start level (1-{TOTAL_LEVELS}, default {start_level}): ').strip()
    if choice.isdigit():
        level = max(1, min(TOTAL_LEVELS, int(choice)))
    else:
        level = start_level
    while level <= TOTAL_LEVELS:
        play_level(level)
        if level % CHECKPOINT_INTERVAL == 0:
            save_checkpoint(level + 1)
            print(f'Checkpoint reached! Progress saved at level {level + 1}.')
        level += 1
    print("You've conquered all 99 levels of Maze Tower!")
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)

if __name__ == '__main__':
    main()
