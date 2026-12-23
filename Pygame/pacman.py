import math
import random
import sys
from collections import deque

import pygame as pg

# ---------------------------------------------------------------- Settings
TILE = 32
FPS = 60
HUD_HEIGHT = 56

# Speeds are in pixels per frame
PACMAN_SPEED = 3
GHOST_SPEED = 2.5
SCARED_SPEED = 1.5
EATEN_SPEED = 6

# Times are in frames (60 frames = 1 second)
SCARED_TIME = 7 * FPS
CAGE_TIME = 5 * FPS    # how long an eaten ghost stays locked in the cage
SCATTER_TIME = 7 * FPS
CHASE_TIME = 20 * FPS
READY_TIME = 2 * FPS
DYING_TIME = int(1.5 * FPS)
LEVEL_CLEAR_TIME = 2 * FPS

# #  wall      .  pellet      o  power pellet
# -  ghost door      P  Pac-Man start
# Every level uses the next maze. After the last one we start again from the first.
MAZES = [
    [  # Level 1
        "###################",
        "#........#........#",
        "#o##.###.#.###.##o#",
        "#.................#",
        "#.##.#.#####.#.##.#",
        "#....#...#...#....#",
        "####.### # ###.####",
        "   #.#       #.#   ",
        "####.# ##-## #.####",
        "    .  #   #  .    ",
        "####.# ##### #.####",
        "   #.#       #.#   ",
        "####.# ##### #.####",
        "#........#........#",
        "#.##.###.#.###.##.#",
        "#o.#.....P.....#.o#",
        "##.#.#.#####.#.#.##",
        "#....#...#...#....#",
        "#.######.#.######.#",
        "#.................#",
        "###################",
    ],
    [  # Level 2
        "###################",
        "#.................#",
        "#o###.###.###.###o#",
        "#.#...#.....#...#.#",
        "#.#.###.###.###.#.#",
        "#.................#",
        "####.#.#####.#.####",
        "   #.#       #.#   ",
        "####.# ##-## #.####",
        "    .  #   #  .    ",
        "####.# ##### #.####",
        "   #.#       #.#   ",
        "####.#.#####.#.####",
        "#.................#",
        "#.###.#######.###.#",
        "#o..#....P....#..o#",
        "###.#.#.###.#.#.###",
        "#.....#.....#.....#",
        "#.#####.###.#####.#",
        "#.................#",
        "###################",
    ],
    [  # Level 3
        "###################",
        "#....#.......#....#",
        "#.##.#.##.##.#.##.#",
        "#o##...##.##...##o#",
        "#....#.......#....#",
        "#.##.#.##.##.#.##.#",
        "#.##.#.##.##.#.##.#",
        "#.##.#       #.##.#",
        "#....# ##-## #....#",
        " .##.  #   #  .##. ",
        "#....# ##### #....#",
        "#.##.#       #.##.#",
        "#.##.#.#####.#.##.#",
        "#.................#",
        "#.####.##.##.####.#",
        "#o...#...P...#...o#",
        "####.#.#####.#.####",
        "#........#........#",
        "#.##.###.#.###.##.#",
        "#.................#",
        "###################",
    ],
    [  # Level 4
        "###################",
        "#........#........#",
        "#.##.###.#.###.##.#",
        "#.#o.#.......#.o#.#",
        "#.#.##.#####.##.#.#",
        "#.................#",
        "##.#.#.#####.#.#.##",
        " #.#.#       #.#.# ",
        "##.#.# ##-## #.#.##",
        "  .  . #   # .  .  ",
        "##.#.# ##### #.#.##",
        " #.#.#       #.#.# ",
        "##.#.#.#####.#.#.##",
        "#.................#",
        "#.##.#.##.##.#.##.#",
        "#..#.#...P...#.#..#",
        "##.#.####.####.#.##",
        "#o...............o#",
        "#.###.###.###.###.#",
        "#.................#",
        "###################",
    ],
    [  # Level 5
        "###################",
        "#...#.........#...#",
        "#.#.#.###.###.#.#.#",
        "#.#...#.....#...#.#",
        "#o###.#.###.#.###o#",
        "#.................#",
        "#.##.#.#####.#.##.#",
        "#.##.#       #.##.#",
        "#.##.# ##-## #.##.#",
        " ..... #   # ..... ",
        "####.# ##### #.####",
        "   #.#       #.#   ",
        "####.#.#####.#.####",
        "#.................#",
        "#.#.###.###.###.#.#",
        "#.#.#....P....#.#.#",
        "#.#.#.###.###.#.#.#",
        "#o......#.#......o#",
        "#.#####.#.#.#####.#",
        "#.................#",
        "###################",
    ],
]
# Wall color of each maze
WALL_COLORS = [
    (50, 80, 255),   # blue
    (255, 70, 160),  # pink
    (40, 200, 90),   # green
    (255, 140, 30),  # orange
    (160, 90, 255),  # purple
]
MAZE = MAZES[0]  # the maze being played now, changed by start_level()
COLS = len(MAZE[0])
ROWS = len(MAZE)
WIDTH = COLS * TILE
HEIGHT = ROWS * TILE + HUD_HEIGHT

TUNNEL_ROW = 9         # leaving the screen on this row wraps to the other side
PACMAN_START = (9, 15)
GHOST_HOME = (9, 9)    # eaten ghosts come back here
GHOST_EXIT = (9, 7)    # the tile just above the ghost door

# Directions as (x, y)
UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)
STOP = (0, 0)
DIRECTIONS = [UP, LEFT, DOWN, RIGHT]

KEYS = {
    pg.K_UP: UP, pg.K_w: UP,
    pg.K_DOWN: DOWN, pg.K_s: DOWN,
    pg.K_LEFT: LEFT, pg.K_a: LEFT,
    pg.K_RIGHT: RIGHT, pg.K_d: RIGHT,
}


# ---------------------------------------------------------------- Maze helpers
def is_blocked(col, row, can_use_door=False):
    if col < 0 or col >= COLS:
        return row != TUNNEL_ROW
    cell = MAZE[row][col]
    return cell == "#" or (cell == "-" and not can_use_door)


def opposite(direction):
    return (-direction[0], -direction[1])


def direction_to(start, goal):
    """Breadth-first search: the first step of the shortest path to goal."""
    queue = deque([(start, None)])
    visited = {start}
    while queue:
        (col, row), first_step = queue.popleft()
        if (col, row) == goal:
            return first_step or STOP
        for d in DIRECTIONS:
            if is_blocked(col + d[0], row + d[1], can_use_door=True):
                continue
            tile = ((col + d[0]) % COLS, row + d[1])
            if tile not in visited:
                visited.add(tile)
                queue.append((tile, first_step or d))
    return STOP


# ---------------------------------------------------------------- Characters
class Character:
    """Something that walks through the maze, one pixel at a time."""

    def __init__(self, tile):
        self.x = tile[0] * TILE
        self.y = tile[1] * TILE
        self.direction = STOP
        self.leftover = 0  # lets us use speeds like 2.5

    @property
    def tile(self):
        return (self.x + TILE // 2) // TILE, (self.y + TILE // 2) // TILE

    @property
    def center(self):
        return self.x + TILE // 2, self.y + TILE // 2

    def on_tile(self):
        """True when standing exactly on a tile, the only place to turn."""
        return self.x % TILE == 0 and self.y % TILE == 0

    def move(self, speed):
        self.leftover += speed
        while self.leftover >= 1:
            self.leftover -= 1
            if self.on_tile():
                self.choose_direction()
            self.x += self.direction[0]
            self.y += self.direction[1]
            # Tunnel: go out one side, come in from the other
            if self.direction == LEFT and self.x <= -TILE:
                self.x = WIDTH
            elif self.direction == RIGHT and self.x >= WIDTH:
                self.x = -TILE


class Pacman(Character):
    def __init__(self):
        super().__init__(PACMAN_START)
        self.direction = LEFT
        self.wanted = LEFT  # the last key pressed, used at the next corner
        self.mouth = 0

    def can_go(self, direction):
        col, row = self.tile
        return not is_blocked(col + direction[0], row + direction[1])

    def choose_direction(self):
        if self.can_go(self.wanted):
            self.direction = self.wanted
        elif not self.can_go(self.direction):
            self.direction = STOP

    def update(self):
        # Turning around is allowed anywhere, not only on a tile
        if self.direction != STOP and self.wanted == opposite(self.direction):
            self.direction = self.wanted
        self.move(PACMAN_SPEED)
        if self.direction != STOP:
            self.mouth += 0.25

    def draw(self, screen, death_progress=None):
        radius = TILE // 2 - 2
        if death_progress is None:
            opening = 45 * abs(math.sin(self.mouth))
            facing = self.direction if self.direction != STOP else self.wanted
        else:
            opening = 180 * death_progress  # the mouth opens until he is gone
            facing = UP
        if opening >= 179:
            return
        pg.draw.circle(screen, "yellow", self.center, radius)
        if opening > 2:
            # The mouth is a black slice drawn on top of the circle
            middle = math.degrees(math.atan2(facing[1], facing[0]))
            points = [self.center]
            for i in range(21):
                angle = math.radians(middle - opening + 2 * opening * i / 20)
                points.append((self.center[0] + (radius + 2) * math.cos(angle),
                               self.center[1] + (radius + 2) * math.sin(angle)))
            pg.draw.polygon(screen, "black", points)


class Ghost(Character):
    def __init__(self, name, color, start, corner, wait):
        super().__init__(start)
        self.name = name
        self.color = color
        self.corner = corner  # where it goes in scatter mode
        self.wait = wait      # frames to wait inside the house
        # "waiting" -> "leaving" -> "roaming" -> (eaten) "eaten" -> "waiting"
        self.state = "roaming" if start == GHOST_EXIT else "waiting"
        self.direction = LEFT if self.state == "roaming" else STOP
        self.scared = False
        self.target = corner

    def choose_direction(self):
        col, row = self.tile
        if self.state == "eaten" and (col, row) == GHOST_HOME:
            self.state = "waiting"
            self.wait = CAGE_TIME
            self.direction = STOP
        if self.state == "waiting":
            return
        if self.state == "leaving" and (col, row) == GHOST_EXIT:
            self.state = "roaming"
            self.direction = LEFT

        if col < 0 or col >= COLS:
            return  # inside the tunnel, keep going straight
        if self.state == "eaten":
            self.direction = direction_to((col, row), GHOST_HOME)
            return
        if self.state == "leaving":
            self.direction = direction_to((col, row), GHOST_EXIT)
            return

        # Ghosts never turn around unless there is no other way
        options = [d for d in DIRECTIONS
                   if d != opposite(self.direction)
                   and not is_blocked(col + d[0], row + d[1])]
        if not options:
            self.direction = opposite(self.direction)
        elif self.scared:
            self.direction = random.choice(options)
        else:
            self.direction = min(options, key=lambda d: math.dist(
                (col + d[0], row + d[1]), self.target))

    def choose_target(self, pacman, red_ghost, scatter):
        """Every ghost hunts in its own way."""
        col, row = pacman.tile
        dx, dy = pacman.direction
        if scatter:
            self.target = self.corner
        elif self.name == "red":     # chases Pac-Man directly
            self.target = (col, row)
        elif self.name == "pink":    # tries to cut him off
            self.target = (col + 4 * dx, row + 4 * dy)
        elif self.name == "cyan":    # attacks from the side opposite to red
            red_col, red_row = red_ghost.tile
            self.target = (2 * (col + 2 * dx) - red_col,
                           2 * (row + 2 * dy) - red_row)
        elif math.dist(self.tile, (col, row)) > 6:
            self.target = (col, row)
        else:                        # orange gets shy when he is close
            self.target = self.corner

    def scare(self):
        if self.state == "eaten":
            return
        self.scared = True
        if self.state == "roaming":
            self.direction = opposite(self.direction)

    def update(self, speed):
        if self.state == "waiting":
            self.wait -= 1
            if self.wait <= 0:
                self.state = "leaving"
            return
        if self.state == "eaten":
            speed = EATEN_SPEED
        elif self.scared:
            speed = SCARED_SPEED
        self.move(speed)

    def draw(self, screen, scared_timer, frame):
        cx, cy = self.center
        r = TILE // 2 - 2
        if self.state != "eaten":
            color = self.color
            if self.scared:
                flashing = scared_timer < 2 * FPS and scared_timer // 12 % 2
                color = "white" if flashing else "blue"
            pg.draw.circle(screen, color, (cx, cy - 1), r)
            pg.draw.rect(screen, color, (cx - r, cy - 1, 2 * r, r - 3))
            wiggle = frame // 8 % 2
            for i in range(4):  # wavy bottom
                foot_y = cy + r - 5 + (i + wiggle) % 2 * 2
                pg.draw.circle(screen, color, (cx - r + 4 + i * 7, foot_y), 4)
            if self.scared:
                face = "red" if color == "white" else "white"
                pg.draw.circle(screen, face, (cx - 5, cy - 4), 2)
                pg.draw.circle(screen, face, (cx + 5, cy - 4), 2)
                mouth = [(cx - 8 + i * 4, cy + 5 - i % 2 * 3) for i in range(5)]
                pg.draw.lines(screen, face, False, mouth, 2)
                return
        dx, dy = self.direction
        for side in (-6, 6):
            pg.draw.circle(screen, "white", (cx + side, cy - 4), 5)
            pg.draw.circle(screen, "blue",
                           (cx + side + 2 * dx, cy - 4 + 2 * dy), 3)


# ---------------------------------------------------------------- The game
class Game:
    def __init__(self):
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption("Pac-Man")
        self.clock = pg.time.Clock()
        self.font = pg.font.Font(None, 36)
        self.big_font = pg.font.Font(None, 48)
        self.high_score = 0
        self.frame = 0
        self.paused = False
        self.new_game()

    def new_game(self):
        self.score = 0
        self.lives = 3
        self.level = 1
        self.start_level()

    def start_level(self):
        global MAZE
        number = (self.level - 1) % len(MAZES)
        MAZE = MAZES[number]
        self.maze_image = self.draw_maze(WALL_COLORS[number])

        self.pellets = set()
        self.power_pellets = set()
        for row, line in enumerate(MAZE):
            for col, cell in enumerate(line):
                if cell == ".":
                    self.pellets.add((col, row))
                elif cell == "o":
                    self.power_pellets.add((col, row))
        self.reset_positions()

    def reset_positions(self):
        self.pacman = Pacman()
        self.ghosts = [
            Ghost("red", "red", GHOST_EXIT, (COLS - 2, 0), 0),
            Ghost("pink", "hotpink", (9, 9), (1, 0), 1 * FPS),
            Ghost("cyan", "cyan", (8, 9), (COLS - 2, ROWS - 1), 4 * FPS),
            Ghost("orange", "orange", (10, 9), (1, ROWS - 1), 8 * FPS),
        ]
        self.scared_timer = 0
        self.ghosts_eaten = 0
        self.mode_timer = 0
        self.set_state("ready", READY_TIME)

    def set_state(self, state, timer=0):
        # ready, playing, dying, level_clear or game_over
        self.state = state
        self.timer = timer

    def add_score(self, points):
        self.score += points
        self.high_score = max(self.high_score, self.score)

    # ------------------------------------------------------------ Input
    def check_user(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                sys.exit()
            elif event.type == pg.KEYDOWN:
                if event.key in KEYS:
                    self.pacman.wanted = KEYS[event.key]
                elif event.key == pg.K_p and self.state != "game_over":
                    self.paused = not self.paused
                elif event.key == pg.K_SPACE and self.state == "game_over":
                    self.new_game()

    # ------------------------------------------------------------ Update
    def update(self):
        if self.paused:
            return
        self.frame += 1
        if self.state == "playing":
            self.update_playing()
        elif self.state != "game_over":
            self.timer -= 1
            if self.timer <= 0:
                self.next_state()

    def next_state(self):
        if self.state == "ready":
            self.set_state("playing")
        elif self.state == "level_clear":
            self.level += 1
            self.start_level()
        elif self.state == "dying":
            self.lives -= 1
            if self.lives > 0:
                self.reset_positions()
            else:
                self.set_state("game_over")

    def update_playing(self):
        self.pacman.update()
        self.eat_pellets()
        if not self.pellets and not self.power_pellets:
            self.set_state("level_clear", LEVEL_CLEAR_TIME)
            return

        if self.scared_timer > 0:
            self.scared_timer -= 1
            if self.scared_timer == 0:
                for ghost in self.ghosts:
                    ghost.scared = False
        else:
            self.mode_timer += 1

        # Ghosts take turns: go to their corners, then chase Pac-Man
        scatter = self.mode_timer % (SCATTER_TIME + CHASE_TIME) < SCATTER_TIME
        # A little faster every level, but never faster than Pac-Man
        speed = min(GHOST_SPEED + 0.1 * (self.level - 1), PACMAN_SPEED - 0.1)

        # Check before and after the ghosts move so nobody slips through
        self.check_ghost_collisions()
        for ghost in self.ghosts:
            ghost.choose_target(self.pacman, self.ghosts[0], scatter)
            ghost.update(speed)
        self.check_ghost_collisions()

    def eat_pellets(self):
        tile = self.pacman.tile
        if tile in self.pellets:
            self.pellets.remove(tile)
            self.add_score(10)
        elif tile in self.power_pellets:
            self.power_pellets.remove(tile)
            self.add_score(50)
            # Higher levels give less time to eat the ghosts
            self.scared_timer = max(SCARED_TIME - 30 * (self.level - 1), 2 * FPS)
            self.ghosts_eaten = 0
            for ghost in self.ghosts:
                ghost.scare()

    def check_ghost_collisions(self):
        if self.state != "playing":
            return
        for ghost in self.ghosts:
            if ghost.state == "eaten":
                continue
            if math.dist(ghost.center, self.pacman.center) > TILE * 0.6:
                continue
            if ghost.scared:
                ghost.scared = False
                ghost.state = "eaten"
                self.ghosts_eaten += 1
                self.add_score(100 * 2 ** self.ghosts_eaten)  # 200, 400, 800...
            else:
                self.set_state("dying", DYING_TIME)
                return

    # ------------------------------------------------------------ Drawing
    def draw_maze(self, color):
        """Draw the walls once; only the edges that touch a corridor."""
        image = pg.Surface((WIDTH, ROWS * TILE))
        dark_color = [c // 5 for c in color]
        for row, line in enumerate(MAZE):
            for col, cell in enumerate(line):
                x, y = col * TILE, row * TILE
                if cell == "-":
                    pg.draw.rect(image, "pink", (x, y + TILE // 2 - 3, TILE, 6))
                if cell != "#":
                    continue
                pg.draw.rect(image, dark_color, (x, y, TILE, TILE))
                right, bottom = x + TILE - 1, y + TILE - 1
                edges = [
                    (UP, (x, y), (right, y)),
                    (DOWN, (x, bottom), (right, bottom)),
                    (LEFT, (x, y), (x, bottom)),
                    (RIGHT, (right, y), (right, bottom)),
                ]
                for (dx, dy), start, end in edges:
                    c, r = col + dx, row + dy
                    outside = not (0 <= c < COLS and 0 <= r < ROWS)
                    if outside or MAZE[r][c] != "#":
                        pg.draw.line(image, color, start, end, 3)
        return image

    def draw_text(self, text, color, center, font=None):
        surface = (font or self.font).render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=center))

    def update_screen(self):
        self.screen.fill("black")
        self.screen.blit(self.maze_image, (0, 0))

        for col, row in self.pellets:
            center = (col * TILE + TILE // 2, row * TILE + TILE // 2)
            pg.draw.circle(self.screen, "white", center, 3)
        if self.frame // 15 % 2 == 0:  # power pellets blink
            for col, row in self.power_pellets:
                center = (col * TILE + TILE // 2, row * TILE + TILE // 2)
                pg.draw.circle(self.screen, "white", center, 9)

        if self.state == "dying":
            self.pacman.draw(self.screen, 1 - self.timer / DYING_TIME)
        elif self.state != "game_over":
            self.pacman.draw(self.screen)
        if self.state in ("ready", "playing"):
            for ghost in self.ghosts:
                ghost.draw(self.screen, self.scared_timer, self.frame)

        self.draw_hud()
        self.draw_message()
        pg.display.update()

    def draw_hud(self):
        y = ROWS * TILE + HUD_HEIGHT // 2
        self.draw_text(f"Score {self.score}", "white", (90, y))
        self.draw_text(f"Best {self.high_score}", "white", (WIDTH // 2 - 30, y))
        self.draw_text(f"Level {self.level}", "white", (WIDTH - 180, y))
        for i in range(self.lives):
            pg.draw.circle(self.screen, "yellow", (WIDTH - 100 + i * 32, y), 11)

    def draw_message(self):
        middle = (WIDTH // 2, 11 * TILE + TILE // 2)
        if self.paused:
            self.draw_text("PAUSED", "white", middle, self.big_font)
        elif self.state == "ready":
            self.draw_text("READY!", "yellow", middle, self.big_font)
        elif self.state == "level_clear":
            self.draw_text("LEVEL CLEAR!", "green", middle, self.big_font)
        elif self.state == "game_over":
            box = pg.Rect(0, 0, 400, 120)
            box.center = middle
            pg.draw.rect(self.screen, "black", box)
            pg.draw.rect(self.screen, "red", box, 3)
            self.draw_text("GAME OVER", "red",
                           (middle[0], middle[1] - 22), self.big_font)
            self.draw_text("Press SPACE to play again", "white",
                           (middle[0], middle[1] + 26))

    def run(self):
        while True:
            self.check_user()
            self.update()
            self.update_screen()
            self.clock.tick(FPS)


if __name__ == "__main__":
    pg.init()
    Game().run()
