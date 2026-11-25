import sys
import os
import glob
import copy
import pygame
from robot import Robot
from enemy import Enemy
from input_config import (
    KEY_CMDS,
    KEY_RUN,
    KEY_UNDO,
    KEY_RESET,
    KEY_CLEAR,
    KEY_LOOP,
    KEY_PI_1,
    KEY_PI_2,
    KEY_PI_3,
    KEY_LOOP_DEC,
)
from game_variables import *
from draw import *
from firebase_bridge import get_current_session, send_result, get_robot_color
from tutorial import Tutorial

from hardware.bmm150joystick import BMM150Joystick
from hardware.pi_inputs import ButtonManager

ACCOUNT_KEY_INPUTS = {
    pygame.K_UP: "F",
    pygame.K_LEFT: "L",
    pygame.K_RIGHT: "R",
}

WALKABLE = {TILE_FLOOR, TILE_KEY, TILE_GOAL}

BUTTON_EVENTS = {
    KEY_PI_1: "PI_1",
    KEY_PI_2: "PI_2",
    KEY_PI_3: "PI_3",
}


def key_for_hardware_button(button_event, state, selected_hardware_move=None):
    """Map the three physical buttons consistently across game states."""
    if button_event == "MENU":
        return pygame.K_m

    if button_event in ("PI_1", "UNDO"):
        if state in ("menu", "difficulty_select"):
            return pygame.K_UP
        if state == "awaiting_loop_count":
            return KEY_LOOP_DEC
        return KEY_UNDO

    if button_event in ("PI_2", "CONFIRM"):
        if state == "profile_key_input":
            return pygame.K_m
        if state in ("menu", "difficulty_select"):
            return pygame.K_RETURN
        if state == "awaiting_loop_count":
            return KEY_LOOP
        return selected_hardware_move if selected_hardware_move is not None else KEY_RUN

    if button_event in ("PI_3", "RESET"):
        if state in ("menu", "difficulty_select"):
            return pygame.K_DOWN
        if state == "awaiting_loop_count":
            return pygame.K_k
        return KEY_RESET

    return None

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
MENU_W, MENU_H = screen.get_size()


#MENU_W = 560 
#MENU_H = 480

def calculate_score(moves_used, optimal_moves, difficulty):
    if moves_used == 0 or optimal_moves is None:
        return 0, 1
    
    ratio = optimal_moves / moves_used
    base_score = int(ratio * 1000)
    #vte inte om vi ska ha multipliers så man blir mer rewarded av 
    multipliers = {DIFF_EASY: 1.0, DIFF_NORMAL: 1.5, DIFF_HARD: 2.0}
    base_score = int(base_score * multipliers.get(difficulty, 1.0))
    #vi kan också ha att man alltid får 1 stjärna
    if ratio >= 1.0:
        stars = 3
    elif ratio >= 0.75:
        stars = 2
    elif ratio >= 0.5:
        stars = 1
    else:
        stars = 0
    
    return base_score, stars

def make_screen(w: int, h: int, fullscreen: bool = False) -> pygame.Surface:
    # Try using hardware acceleration + double buffering
    flags = pygame.DOUBLEBUF | pygame.HWSURFACE 
    
    if fullscreen:
        flags |= pygame.FULLSCREEN
    
    try:
        # If SCALED is causing the crash, we try without it first
        return pygame.display.set_mode((w, h), flags)
    except pygame.error:
        # Fallback to basic settings if the above fails
        return pygame.display.set_mode((w, h))

def flip_screen(surf: pygame.Surface):
    pygame.display.flip()

def to_logical(pos: tuple) -> tuple:
    return pos

def toggle_fullscreen(w: int, h: int, is_fullscreen: bool) -> tuple:
    """Växla stabilt mellan fönster och fullscreen utan upplösningsbyte."""
    new_fullscreen = not is_fullscreen
    return make_screen(w, h, new_fullscreen), new_fullscreen

def find_maps() -> list:
    maps = sorted(glob.glob(os.path.join("maps", "*.txt")))
    return maps if maps else [os.path.join("maps", "map2.txt")]

def level_filename(level_id: str) -> str:
    """Returnera bara filnamnet från Firebase-värden som map.txt, maps/map.txt eller maps\\map.txt."""
    return os.path.basename(str(level_id).replace("\\", "/"))

def find_map_index(available_maps: list, level_id: str):
    target = level_filename(level_id)
    for i, path in enumerate(available_maps):
        if level_filename(path) == target:
            return i
    return None

def map_title(path: str) -> str:
    """Läs titel från första icke3 tomma kommentarraden i filen."""
    skip = {'brickvärden', 'brickvarden', 'tillägg', 'map.txt'}
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('#'):
                    content = line.lstrip('#').strip(' \t–-')
                    if content and len(content) < 50:
                        if not any(s in content.lower() for s in skip):
                            return content
    except Exception:
        pass
    return os.path.basename(path).replace('.txt', '').replace('_', ' ').upper()

def make_font(size: int, bold: bool = False) -> pygame.font.Font:
    """Försök hitta en vettig sans serif font, annars default."""
    for name in ['dejavusans', 'freesans', 'liberationsans', 'arial', 'helvetica']:
        path = pygame.font.match_font(name, bold=bold)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)

def load_map(path: str):
    """Läs in en karta från fil och returnera (grid, start_pos, enemy_spawns).
    grid är en 2D lista av heltal där varje heltal representerar en bricktyp.
    start_pos är en (x, y) tuple med robotens startposition. Annars"""
    START_TILES = {3, 6}
    grid, start, enemy_spawns = [], None, []
    row_index = 0

    optimal_moves = None 
    teaches = None #för tutorial levels
    with open(path, encoding='utf-8') as f:
        """För varje rad i filen:
        Ignorera tomma rader och kommentarer (rader som börjar med #).
        Annars, dela raden i delar baserat på mellanslag och konvertera varje del till ett heltal."""
        for line in f:
            line = line.strip()
            if line.startswith('# OPTIMAL'): #för score calculation
                optimal_moves = int(line.split()[-1])
                continue
            if line.startswith('# TEACHES'):
                teaches = line.replace('# TEACHES', '').strip()
                continue
            if not line or line.startswith('#'):
                continue
            row = list(map(int, line.split('#')[0].split()))
            for x, v in enumerate(row):
                if v in START_TILES:
                    start, row[x] = (x, row_index), TILE_FLOOR
                elif v == TILE_ENEMY:
                    enemy_spawns.append((x, row_index))
                    row[x] = TILE_FLOOR
            grid.append(row)
            row_index += 1
    if start is None:
        for gy, row in enumerate(grid):
            for gx, v in enumerate(row):
                if v == TILE_FLOOR:
                    start = (gx, gy); break
            if start:
                break
        if start is None:
            start = (0, 0)
    return grid, start, enemy_spawns, optimal_moves, teaches

def _initial_enemy_direction(grid, ex, ey):
    """Enemy riktning baserat på om det finns gångbara brickor till vänster eller höger, annars nedåt."""
    left_ok  = 0 <= ex - 1 < len(grid[ey]) and grid[ey][ex - 1] in WALKABLE
    right_ok = 0 <= ex + 1 < len(grid[ey]) and grid[ey][ex + 1] in WALKABLE
    return 'left' if (left_ok or right_ok) else 'down'

def spawn_enemies(grid, spawns):
    return [Enemy(x, y, _initial_enemy_direction(grid, x, y)) for x, y in spawns]

def tile_at(grid, x, y, moving_blocks=None, step_count=0, timed_tiles=None):
    # Default safety
    if moving_blocks is None:
        moving_blocks = []
    if timed_tiles is None:
        timed_tiles = {}

    # Moving blocks = walls
    for b in moving_blocks:
        if b["x"] == x and b["y"] == y:
            return TILE_WALL

    # Timed tiles
    if not is_timed_tile_active(x, y, step_count, timed_tiles):
        return TILE_WALL

    # Grid bounds
    if 0 <= y < len(grid) and 0 <= x < len(grid[y]):
        return grid[y][x]

    return TILE_WALL

def is_timed_tile_active(x, y, step_count, timed_tiles):
    if (x, y) not in timed_tiles:
        return True

    tile = timed_tiles[(x, y)]
    period = tile["period"]
    on_time = tile["on_time"]

    cycle_pos = step_count % period
    return cycle_pos < on_time

def update_timed_tiles(timed_tiles, step_count):
    # No grid mutation anymore 
    pass


def is_loop_open(cmd_queue):
    """Returnera True om det finns en 'loop_open' utan matchande 'loop_close' i cmd_queue."""
    opens  = sum(1 for n, *_ in cmd_queue if n == 'loop_open')
    closes = sum(1 for n, *_ in cmd_queue if n == 'loop_close')
    return opens > closes

def reset_inputs(cmd_queue, exec_list, robot, enemies, grid, orig_grid, rows, timed_tiles, moving_blocks=None, orig_moving_blocks=None, keep_queue=False):
    for y in range(rows):
        grid[y] = orig_grid[y][:]
    robot.reset()
    for tile in timed_tiles.values():
        tile["start_step"] = 0
    for e in enemies: e.reset()
    if moving_blocks is not None and orig_moving_blocks is not None:
        moving_blocks.clear()
        for b in orig_moving_blocks:
            moving_blocks.append(b.copy())
    if not keep_queue:
        cmd_queue.clear()
    exec_list.clear()

def move_enemies(enemies, grid, moving_blocks, step_count, timed_tiles):
    """För varje fiende, försök flytta i nuvarande riktning. Om det inte går, vänd och försök igen."""
    for enemy in enemies:
        dx, dy = enemy.delta()
        nx, ny = enemy.x + dx, enemy.y + dy
        if tile_at(grid, nx, ny, moving_blocks, step_count, timed_tiles) in WALKABLE:
            enemy.x, enemy.y = nx, ny
        else:
            enemy.reverse()
            dx, dy = enemy.delta()
            nx, ny = enemy.x + dx, enemy.y + dy
            if tile_at(grid, nx, ny, moving_blocks, step_count, timed_tiles) in WALKABLE:
                enemy.x, enemy.y = nx, ny

def check_enemy_collision(robot, enemies):
    return any(e.x == robot.x and e.y == robot.y for e in enemies)

def expand_loops(prog, preview=False):
    """Returnera en ny lista där alla loopar i prog har expanderats ut. Om preview=True, 
    behandla oavslutade loopar som om de bara skulle köras en gång 
    (för att simulera slutläge utan att behöva gissa loop-count)."""
    result = []
    i = 0
    while i < len(prog):
        name, label, extra = prog[i]
        if name == 'loop_open':
            reps = extra if isinstance(extra, int) and extra > 0 else 1
            body, j, found_close = [], i + 1, False
            while j < len(prog):
                if prog[j][0] == 'loop_close':
                    found_close = True; j += 1; break
                body.append(prog[j]); j += 1
            if not found_close and not preview: reps = 1
            for _ in range(reps): result.extend(body)
            i = j
        elif name == 'loop_close':
            i += 1
        else:
            result.append((name, label, extra)); i += 1
    return result

def simulate_final_state(cmd_queue, orig_grid, robot, enemies, moving_blocks, step_count, timed_tiles):
    """Simulera slutläge för ghost visning. Returnerar (robot, enemies) eller (None, []) om roboten dör."""
    sim_moving_blocks = [b.copy() for b in moving_blocks]
    moving_blocks = moving_blocks or []
    timed_tiles = timed_tiles or {}
    try:
        sim_robot = copy.deepcopy(robot)
        sim_robot.reset()
        sim_grid = [row[:] for row in orig_grid]
        sim_enemies = copy.deepcopy(enemies)
        for e in sim_enemies:
            e.reset()

        for name, _, __ in expand_loops(cmd_queue, preview=True):
            if name == 'forward':
                nx, ny   = sim_robot.peek_forward()
                target_v = tile_at(sim_grid, nx, ny, sim_moving_blocks, step_count, timed_tiles)
                if target_v == TILE_WALL:
                    pass
                elif target_v == TILE_DOOR:
                    if sim_robot.has_key:
                        sim_grid[ny][nx] = TILE_FLOOR
                        sim_robot.step_forward()
                    else:
                        pass
                else:
                    sim_robot.step_forward()
                    t = tile_at(sim_grid, nx, ny, sim_moving_blocks, step_count, timed_tiles)
                    if t == TILE_KEY:
                        sim_robot.has_key = True
                        sim_grid[sim_robot.y][sim_robot.x] = TILE_FLOOR
                    elif t == TILE_GOAL:
                        move_enemies(sim_enemies, sim_grid, sim_moving_blocks, step_count, timed_tiles)
                        break
            elif name == 'turn_left':
                sim_robot.turn_left()
            elif name == 'turn_right':
                sim_robot.turn_right()

            move_enemies(sim_enemies, sim_grid, sim_moving_blocks, step_count, timed_tiles)

        return sim_robot, sim_enemies
    except Exception:
        return None, []

# Ritrelaterade konstanter och funktioner för menyval
ITEM_H  = 56
LIST_Y  = 160

def menu_item_rect(i, W):
    return pygame.Rect(30, LIST_Y + i * ITEM_H - 4, W - 60, ITEM_H - 4)

def menu_item_at(pos, n_items, W):
    for i in range(n_items):
        if menu_item_rect(i, W).collidepoint(pos):
            return i
    return None

def update_moving_blocks(moving_blocks, grid, step_count, timed_tiles):
    for b in moving_blocks:
        dx, dy = 0, 0

        if b["dir"] == "right":
            dx = 1
        elif b["dir"] == "left":
            dx = -1
        elif b["dir"] == "up":
            dy = -1
        elif b["dir"] == "down":
            dy = 1

        nx = b["x"] + dx
        ny = b["y"] + dy

        # Check grid bounds
        if not (0 <= ny < len(grid) and 0 <= nx < len(grid[ny])):
            blocked = True
        else:
            base_tile = grid[ny][nx]
            blocked = base_tile not in WALKABLE

        # Check collision with OTHER moving blocks
        for other in moving_blocks:
            if other is not b and other["x"] == nx and other["y"] == ny:
                blocked = True
                break

        if not blocked:
            b["x"] = nx
            b["y"] = ny
        else:
            # Reverse direction
            if b["dir"] == "right":
                b["dir"] = "left"
            elif b["dir"] == "left":
                b["dir"] = "right"
            elif b["dir"] == "up":
                b["dir"] = "down"
            elif b["dir"] == "down":
                b["dir"] = "up"

def handle_block_player_collision(robot, moving_blocks, grid, step_count, timed_tiles):
    for b in moving_blocks:
        # If block is on player → attempt push
        if robot.x == b["x"] and robot.y == b["y"]:
            dx, dy = 0, 0

            if b["dir"] == "right":
                dx = 1
            elif b["dir"] == "left":
                dx = -1
            elif b["dir"] == "up":
                dy = -1
            elif b["dir"] == "down":
                dy = 1

            nx = robot.x + dx
            ny = robot.y + dy

            target = tile_at(grid, nx, ny, moving_blocks, step_count, timed_tiles)

            # Can push
            if target in WALKABLE:
                robot.x = nx
                robot.y = ny
            else:
                # CRUSH
                return "crushed"

    return None

def main():
    pygame.init()
    pygame.display.set_caption("CODATRAIL")
    clock = pygame.time.Clock()
    tutorial = Tutorial()
    is_tutorial = False
    # Hardware input
    try:
        joystick = BMM150Joystick()

    except Exception as exc:

        print(f"Joystick unavailable: {exc}")

        class DummyJoystick:

            def get_direction_event(self):
                return None

        joystick = DummyJoystick()

    try:
        buttons = ButtonManager()

    except Exception as exc:

        print(f"Buttons unavailable: {exc}")

        class DummyButtons:

            def update(self):
                return []

        buttons = DummyButtons()

    font  = make_font(22, bold=True)
    sfont = make_font(16)
    mfont = make_font(44, bold=True)

    available_maps = find_maps()
    map_titles = [map_title(p) for p in available_maps]

    #för tutorial maps
    map_teaches = []

    for path in available_maps:
        _, _, _, _, t = load_map(path)
        map_teaches.append(t or "")
 

    #för score calculation
    moves_used = 0
    optimal_moves = None
    teaches = None

    # Välj level baserat på vad webben valt i Firebase
    # Välj level + difficulty baserat på vad webben valt i Firebase
    current_uid = None
    current_level_id = None

    selected_map = 0
    difficulty = DIFF_NORMAL
    selected_difficulty = 1
    _DIFF_KEYS = [DIFF_EASY, DIFF_NORMAL, DIFF_HARD]

    difficulty_map = {
        "easy": DIFF_EASY,
        "normal": DIFF_NORMAL,
        "hard": DIFF_HARD,
    }
    difficulty_index_map = {
        "easy": 0,
        "normal": 1,
        "hard": 2,
    }

    profile_key_buffer = []
    profile_message = "Ange din profilkod  (UPP=F  VÄNSTER=L  HÖGER=R)"

    screen_w, screen_h = MENU_W, MENU_H
    screen = make_screen(screen_w, screen_h, fullscreen=True)
    fullscreen = True

    # Spelvariabler
    grid = orig_grid = None
    robot    = None
    enemies  = []
    cmd_queue, exec_list = [], []
    ROWS = COLS = 0
    state      = 'profile_key_input'
    step_timer = 0.0
    message    = ""
    selected_hardware_move = None
    loop_count = 1
    timed_tiles = {}
    step_count = 0
    moving_blocks = []
    orig_moving_blocks = []


    # Svårighetsgrad
    # difficulty          = DIFF_NORMAL   # 'easy' 'normal' 'hard'
    # selected_difficulty = 1 # index i listan (0=lätt, 1=normal, 2=svår)
    # _DIFF_KEYS = [DIFF_EASY, DIFF_NORMAL, DIFF_HARD]

    def start_game():
        """Ladda vald bana och gå till spel läge."""
        nonlocal timed_tiles, step_count, moving_blocks, orig_moving_blocks
        nonlocal grid, orig_grid, ROWS, COLS, robot, enemies
        nonlocal cmd_queue, exec_list, state, message, loop_count
        nonlocal screen, screen_w, screen_h, fullscreen, current_level_id
        nonlocal optimal_moves, teaches
        nonlocal tutorial, is_tutorial

        map_name = os.path.basename(available_maps[selected_map])
        if 'tutorial' in map_name:
            tutorial = Tutorial(map_name)
            state = 'tutorial'
            is_tutorial = True
        else:
            state = 'idle'

        if current_level_id is None:
            current_level_id = os.path.basename(available_maps[selected_map])

        grid, start_pos, enemy_spawns, optimal_moves ,teaches = load_map(available_maps[selected_map])
        timed_tiles.clear()

        for y, row in enumerate(grid):
            for x, v in enumerate(row):
                if v == TILE_TIMED:
                    timed_tiles[(x, y)] = {
                        "period": 10,   # total cycle length
                        "on_time": 5,   # active duration
                        "offset": 0     # phase shift (for later)
                    }

        moving_blocks.clear()

        for y, row in enumerate(grid):
            for x, v in enumerate(row):

                if v == TILE_MOVING_H:
                    moving_blocks.append({
                        "x": x,
                        "y": y,
                        "origin": (x, y),
                        "dir": "right",
                        "range": 3,
                        "step": 0
                    })
                    grid[y][x] = TILE_FLOOR

                elif v == TILE_MOVING_V:
                    moving_blocks.append({
                        "x": x,
                        "y": y,
                        "origin": (x, y),
                        "dir": "up",
                        "range": 3,
                        "step": 0
                    })
                    grid[y][x] = TILE_FLOOR

        orig_moving_blocks = [b.copy() for b in moving_blocks]
        ROWS      = len(grid)
        COLS      = max(len(r) for r in grid)
        orig_grid = [row[:] for row in grid]
        robot_color = get_robot_color(current_uid) if current_uid else "orange"
        robot     = Robot(*start_pos, 'right', robot_color)
        enemies   = spawn_enemies(grid, enemy_spawns)
        cmd_queue, exec_list = [], []
        message = ""; loop_count = 1
        if 'tutorial' not in available_maps[selected_map]:
            is_tutorial = False
        screen_w = COLS * TILE
        screen_h = ROWS * TILE + PANEL_H
        if fullscreen:
            screen = make_screen(0, 0, True)
        else:
            screen = make_screen(screen_w, screen_h, False)


#    if auto_start_from_web:
#        start_game()        
    def go_to_menu():
        """Återgå till kartvalsmenyn."""
        nonlocal state, screen, screen_w, screen_h, fullscreen
        state = 'profile_key_input'
        screen_w, screen_h = MENU_W, MENU_H
        screen = make_screen(screen_w, screen_h, fullscreen)

    def run_program():

        nonlocal exec_list
        nonlocal moves_used
        nonlocal step_timer
        nonlocal state
        nonlocal message
        nonlocal step_count

        if cmd_queue:

            for y in range(ROWS):
                grid[y] = orig_grid[y][:]

            robot.reset()

            for e in enemies:
                e.reset()

            step_count = 0

            for tile in timed_tiles.values():
                tile["start_step"] = 0

            exec_list = expand_loops(cmd_queue)

            moves_used = len(cmd_queue)

            step_timer = 0.0

            message = ""

            state = 'running'

        else:

            message = (
                "Sequence is empty! "
                "Add new steps to guide the robot to the goal!"
            )

    while True:
        dt = clock.tick(FPS) / 1000.0
                # -------------------------
        # -------------------------
        # Hardware joystick input
        # -------------------------

        direction = joystick.get_direction_event()

        # -------------------------
        # MENU NAVIGATION
        # -------------------------

        if state == 'profile_key_input':
            selected_hardware_move = None

            if direction == "UP":

                pygame.event.post(
                    pygame.event.Event(
                        pygame.KEYDOWN,
                        key=pygame.K_UP
                    )
                )

            elif direction == "DOWN":

                pygame.event.post(
                    pygame.event.Event(
                        pygame.KEYDOWN,
                        key=pygame.K_DOWN
                    )
                )

            elif direction == "LEFT":

                pygame.event.post(
                    pygame.event.Event(
                        pygame.KEYDOWN,
                        key=pygame.K_LEFT
                    )
                )

            elif direction == "RIGHT":

                pygame.event.post(
                    pygame.event.Event(
                        pygame.KEYDOWN,
                        key=pygame.K_RIGHT
                    )
                )

        elif state in ('menu', 'difficulty_select', 'awaiting_loop_count'):
            selected_hardware_move = None

        # -------------------------
        # GAMEPLAY SELECTION
        # -------------------------

        else:

            if direction == "LEFT":
                selected_hardware_move = pygame.K_LEFT

            elif direction == "RIGHT":
                selected_hardware_move = pygame.K_RIGHT

            elif direction == "UP":
                selected_hardware_move = pygame.K_UP
            
            elif direction == "NONE":
                selected_hardware_move = None

            elif direction == "LOOP":
                selected_hardware_move = KEY_LOOP
        
        for button_event in buttons.update():
            key = key_for_hardware_button(button_event, state, selected_hardware_move)
            if key is None:
                continue

            pygame.event.post(
                pygame.event.Event(
                    pygame.KEYDOWN,
                    key=key
                )
            )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                screen, fullscreen = toggle_fullscreen(screen_w, screen_h, fullscreen)

            if event.type == pygame.KEYDOWN and event.key in (KEY_PI_1, KEY_PI_3):
                pressed = pygame.key.get_pressed()
                if pressed[KEY_PI_1] and pressed[KEY_PI_3]:
                    event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m)

            if event.type == pygame.KEYDOWN and event.key in BUTTON_EVENTS:
                key = key_for_hardware_button(
                    BUTTON_EVENTS[event.key],
                    state,
                    selected_hardware_move,
                )
                if key is None:
                    continue
                event = pygame.event.Event(pygame.KEYDOWN, key=key)

            if state == 'profile_key_input':
                if event.type == pygame.KEYDOWN:
                    if event.key in ACCOUNT_KEY_INPUTS and len(profile_key_buffer) < 4:
                        profile_key_buffer.append(ACCOUNT_KEY_INPUTS[event.key])
                    elif event.key == pygame.K_BACKSPACE:
                        if profile_key_buffer:
                            profile_key_buffer.pop()
                    elif event.key == pygame.K_ESCAPE:
                        profile_key_buffer = []
                        profile_message = "Ange din profilkod  (UPP=F  VÄNSTER=L  HÖGER=R)"
                    elif event.key == pygame.K_m:
                        state = 'menu'
                        profile_key_buffer = []
                        profile_message = "Ange din profilkod  (UPP=F  VÄNSTER=L  HÖGER=R)"

                    if len(profile_key_buffer) == 4:
                        entered_key = "".join(profile_key_buffer)
                        current_uid, current_session = get_current_session(entered_key)

                        if current_session:
                            selected_level = current_session.get("selectedLevel")
                            selected_level_difficulty = current_session.get("selectedDifficulty", "normal")

                            if selected_level:
                                selected_map_index = find_map_index(available_maps, selected_level)
                                if selected_map_index is not None:
                                    selected_map = selected_map_index
                                    current_level_id = level_filename(selected_level)
                                    difficulty = difficulty_map.get(selected_level_difficulty, DIFF_NORMAL)
                                    selected_difficulty = difficulty_index_map.get(selected_level_difficulty, 1)
                                    profile_key_buffer = []
                                    start_game()
                                else:
                                    profile_message = f"Level hittades inte: {selected_level}"
                                    profile_key_buffer = []
                            else:
                                profile_message = "Session saknar level, försök igen"
                                profile_key_buffer = []
                        else:
                            profile_message = f"Ingen session hittades för {entered_key}, försök igen"
                            profile_key_buffer = []

            elif state == 'menu':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected_map = (selected_map - 1) % len(available_maps)
                    elif event.key == pygame.K_DOWN:
                        selected_map = (selected_map + 1) % len(available_maps)
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        state = 'difficulty_select'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = menu_item_at(to_logical(event.pos), len(available_maps), MENU_W)
                    if clicked is not None:
                        if clicked == selected_map:
                            state = 'difficulty_select'
                        else:
                            selected_map = clicked

            elif state == 'difficulty_select':
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected_difficulty = (selected_difficulty - 1) % 3
                    elif event.key == pygame.K_DOWN:
                        selected_difficulty = (selected_difficulty + 1) % 3
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        difficulty = _DIFF_KEYS[selected_difficulty]
                        start_game()
                    elif event.key in (pygame.K_ESCAPE, pygame.K_m):
                        state = 'menu'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    clicked = diff_item_at(to_logical(event.pos), MENU_W)
                    if clicked is not None:
                        if clicked == selected_difficulty:
                            difficulty = _DIFF_KEYS[selected_difficulty]
                            start_game()
                        else:
                            selected_difficulty = clicked
            elif state == 'tutorial':
                message = tutorial.message
                if event.type == pygame.KEYDOWN:
                    if tutorial.handle_any_key():
                        message = tutorial.message
                        continue
                        

                    if event.key in KEY_CMDS:
                        cmd = KEY_CMDS[event.key][0]
                        step = tutorial.current_step()
                        if step and (step["wait_for"] == cmd): # or step["wait_for"] == "run"
                            cmd_queue.append(KEY_CMDS[event.key])
                            tutorial.handle_command(cmd)
                        else:
                            tutorial.handle_command(cmd)
                            message = tutorial.message

                    elif event.key == KEY_UNDO:
                        if cmd_queue:
                            cmd_queue.pop()
                            if tutorial.step_index > 0:
                                #gå tbx ett steg i tutorial om inte på första steget
                                tutorial.step_index -= 1
                                step = tutorial.steps[tutorial.step_index]
                                tutorial.message = step["message"]
                                tutorial.waiting_for_any_key = step["wait_for"] is None
                        message = tutorial.message

                    elif event.key == KEY_RUN:
                        if tutorial.handle_run():
                            # run the program normally
                            exec_list = expand_loops(cmd_queue)
                            moves_used = len(cmd_queue)
                            step_timer = 0.0
                            state = 'running'
                        message = tutorial.message
                    elif event.key == KEY_LOOP:
                        step = tutorial.current_step()
                        if step and step["wait_for"] in ("loop_open", "loop_close", "loop_confirm"):
                            if is_loop_open(cmd_queue):
                                cmd_queue.append(('loop_close', ']', None))

                                tutorial.handle_command('loop_close')
                                
                            else:
                                tutorial.handle_command('loop_open')
                                
                                loop_count = 1
                                state = 'awaiting_loop_count'
                            message = tutorial.message

                    if tutorial.is_complete:
                        state = 'idle'
                

            elif state != 'menu':
                """Under spelets gång, hantera knapptryckningar för att lägga till kommandon, starta programmet, eller återgå till menyn."""
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if get_reset_button_rect(ROWS, COLS).collidepoint(to_logical(event.pos)):
                        reset_inputs(cmd_queue, exec_list, robot, enemies, grid, orig_grid, ROWS, timed_tiles, moving_blocks, orig_moving_blocks)
                        
                        state = 'idle'; message = ""

                if event.type == pygame.KEYDOWN:
                    # M tillbaka till menyn (ej under körning)
                    if event.key == pygame.K_m and state != 'running':
                        go_to_menu()
                        continue

                    if event.key in (KEY_RESET, KEY_CLEAR):
                        if state == 'lost':
                            reset_inputs(cmd_queue, exec_list, robot, enemies, grid, orig_grid, ROWS, timed_tiles, moving_blocks, orig_moving_blocks, keep_queue=True)
                            step_count = 0
                            state = 'idle'; message = ""
                        else:
                            reset_inputs(cmd_queue, exec_list, robot, enemies, grid, orig_grid, ROWS, timed_tiles, moving_blocks, orig_moving_blocks)
                            step_count = 0
                            state = 'idle'; message = ""

                    elif state == 'awaiting_loop_count':
                        
                        if event.key == pygame.K_k:
                            
                            loop_count = min(loop_count + 1, 9)
                        elif event.key == KEY_LOOP_DEC:
                            loop_count = max(loop_count - 1, 0)
                        elif event.key == KEY_LOOP:

                            if loop_count == 0:
                                loop_count = 1
                                state = 'tutorial' if is_tutorial else 'idle'
                                message = tutorial.message if is_tutorial else ""
                                continue
                            
                            #göra så loop count måste vara den vi sagt det ska vara i tutorial
                            if is_tutorial: # så rätt meddelande visas i tut
                                if tutorial.handle_loop_confirm(loop_count):
                                    cmd_queue.append(('loop_open', f'[x{loop_count}', loop_count))
                                    loop_count = 1; 
                                    message = tutorial.message
                                    state = 'tutorial'
                                else:
                                    message = tutorial.message
                            else:
                                cmd_queue.append(('loop_open', f'[x{loop_count}', loop_count))
                                loop_count = 1; 
                                state = 'idle'
                        elif event.key == KEY_UNDO:
                            loop_count = 1; state = 'idle'

                    elif state == 'idle':
                        if event.key in KEY_CMDS:
                            if len(cmd_queue) < MAX_CMDS:
                                cmd_queue.append(KEY_CMDS[event.key])
                        elif event.key == KEY_LOOP:
                            if len(cmd_queue) < MAX_CMDS:
                                if is_loop_open(cmd_queue):
                                    cmd_queue.append(('loop_close', ']', None))
                                else:
                                    loop_count = 1; state = 'awaiting_loop_count'
                        elif event.key == KEY_UNDO:
                            if cmd_queue: cmd_queue.pop()
                            message = ""
                        elif event.key == KEY_RUN:

                            run_program()

        if state == 'running':
            """Om det är dags för nästa steg i programmet, kör det och uppdatera fienderna."""
            step_timer += dt
            update_timed_tiles(timed_tiles, step_count)

            if step_timer >= STEP_DELAY:
                step_timer = 0.0
                step_count += 1

                # -------------------------
                # 1. PLAYER FIRST
                # -------------------------
                if not exec_list:
                    reset_inputs(cmd_queue, exec_list, robot, enemies, grid, orig_grid, ROWS, timed_tiles, moving_blocks, orig_moving_blocks, keep_queue=True)
                    
                    if is_tutorial:
                        message = tutorial.message
                        state = 'tutorial'
                    else:
                        message = "Sequence ended before reaching the goal. Can you add moves to the sequence or change the path taken?"
                        state = 'idle'
                else:
                    name, _, __ = exec_list.pop(0)

                    if name == 'forward':
                        nx, ny = robot.peek_forward()
                        target_v = tile_at(grid, nx, ny, moving_blocks, step_count, timed_tiles)

                        if target_v == TILE_WALL:
                            message = "You walked into a wall. Try a different direction!"

                        elif target_v == TILE_DOOR:
                            if robot.has_key:
                                grid[ny][nx] = TILE_FLOOR
                                robot.step_forward()
                                message = "The door opened!"
                            else:
                                message = "The door is locked. Find the key first!"

                        else:
                            robot.step_forward()
                            if is_tutorial and tutorial.check_tile(robot.x, robot.y):
                                message = tutorial.message

                            t = tile_at(grid, nx, ny, moving_blocks, step_count, timed_tiles)

                            if t == TILE_KEY:
                                robot.has_key = True
                                grid[robot.y][robot.x] = TILE_FLOOR
                                if not is_tutorial:
                                    message = "The key was picked up!"

                            elif t == TILE_GOAL:
                                exec_list.clear()
                                state = 'won'
                                if is_tutorial:
                                    message = "Great job! You completed the tutorial!"
                                else:
                                    score, stars = calculate_score(moves_used, optimal_moves, difficulty)
                                    message = f"Congratulations! You reached the goal! 🎉 Score: {score}, stars: {stars}"
                                    
                                    if current_uid:
                                        send_result(current_uid, current_level_id, 'won', moves_used, score, stars)
                                    else:
                                        print("DEBUG: Ingen användare inloggad")

                                

                    elif name == 'turn_left':
                        robot.turn_left()

                    elif name == 'turn_right':
                        robot.turn_right()

                # Only continue simulation if still running
                if state != 'running':
                    continue

                # -------------------------
                # 2. MOVE BLOCKS
                # -------------------------
                update_moving_blocks(moving_blocks, grid, step_count, timed_tiles)

                # -------------------------
                # 3. HANDLE COLLISION / CRUSH
                # -------------------------
                result = handle_block_player_collision(robot, moving_blocks, grid, step_count, timed_tiles)

                if result == "crushed":
                    message = "You got crushed! AVoid moving blocks or time it better!"
                    state = 'lost'
                    exec_list.clear()
                    continue

                # -------------------------
                # 4. ENEMIES LAST
                # -------------------------
                move_enemies(enemies, grid, moving_blocks, step_count, timed_tiles)

                if check_enemy_collision(robot, enemies):
                    message = "You were captured! Can you find a safer path?"
                    state = 'lost'

                    if current_uid:
                        send_result(current_uid, current_level_id, 'lost', moves_used)

                    continue

            # -------------------------
            # 5. TIMED TILE CHECK (after everything)
            # -------------------------
            if not is_timed_tile_active(robot.x, robot.y, step_count, timed_tiles):
                message = "You fell down! Time it better!"
                state = 'lost'
                exec_list.clear()
                continue

        if state == 'profile_key_input':
            screen.fill(BG)
            title_surf = mfont.render("CODATRAIL", True, C_ORANGE)
            msg_surf = sfont.render(profile_message, True, C_WHITE)
            entered = "  ".join(profile_key_buffer) if profile_key_buffer else "_"
            code_surf = font.render(entered, True, C_YELLOW)
            hint_surf = sfont.render(f"{len(profile_key_buffer)}/4 inmatade", True, C_GRAY)
            local_surf = sfont.render("M = lokal banmeny utan Firebase", True, C_GRAY)
            screen.blit(title_surf, title_surf.get_rect(centerx=MENU_W // 2, y=60))
            screen.blit(msg_surf, msg_surf.get_rect(centerx=MENU_W // 2, y=160))
            screen.blit(code_surf, code_surf.get_rect(centerx=MENU_W // 2, y=220))
            screen.blit(hint_surf, hint_surf.get_rect(centerx=MENU_W // 2, y=280))
            screen.blit(local_surf, local_surf.get_rect(centerx=MENU_W // 2, y=330))
        elif state == 'menu':
            screen.fill(BG)
            draw_menu(screen, map_titles, selected_map,
                      font, sfont, mfont, MENU_W, MENU_H)
        elif state == 'difficulty_select':
            draw_difficulty_screen(screen, selected_difficulty,
                                   font, sfont, mfont,
                                   MENU_W, MENU_H,
                                   map_titles[selected_map])
        else:
            draw_grid(screen, grid, sfont, timed_tiles, step_count)
            # Draw moving blocks
            for b in moving_blocks:
                rect = pygame.Rect(b["x"] * TILE, b["y"] * TILE, TILE, TILE)
                pygame.draw.rect(screen, (200, 100, 50), rect)  # orange-ish block

            ghost_rob = None
            ghost_enm = []
            if state == 'idle' and cmd_queue and difficulty in (DIFF_EASY, DIFF_NORMAL):
                ghost_rob, ghost_enm = simulate_final_state(cmd_queue, orig_grid, robot, enemies, moving_blocks, step_count, timed_tiles)

            if difficulty == DIFF_EASY and ghost_rob:
                draw_ghost_enemies(screen, ghost_enm)
                draw_ghost_robot(screen, ghost_rob)

            draw_enemies(screen, enemies)
            draw_robot(screen, robot)

            display = exec_list if state == 'running' else cmd_queue
            active_first = (state == 'running')

            selected_cmd = None
            if selected_hardware_move in KEY_CMDS:
                selected_cmd = KEY_CMDS[selected_hardware_move]

            tutorial_message = tutorial.message if is_tutorial else ""

            draw_panel(
                screen,
                display,
                active_first,
                font,
                sfont,
                message,
                state,
                ROWS,
                COLS,
                robot.has_key,
                loop_count=loop_count,
                selected_cmd=selected_cmd,
                is_tutorial=is_tutorial,
                tutorial_message=tutorial_message
            )

            if difficulty == DIFF_NORMAL and ghost_rob and state == 'idle' and not message:
                draw_direction_indicator(screen, ghost_rob.direction,
                                         ROWS, COLS, sfont)

        flip_screen(screen)


if __name__ == '__main__':
    main()
