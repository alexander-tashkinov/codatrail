from collections import deque

"""Lösare för maps i CodaTrail. Används inte i spelet.
BRF metod från Gemini"""

MAP_FILE = "maps/map4.txt"

TILE_HOLE  = 0
TILE_FLOOR = 1
TILE_GOAL  = 2
TILE_KEY   = 4
TILE_DOOR  = 5
TILE_ENEMY = 7
WALKABLE   = {TILE_FLOOR, TILE_KEY, TILE_GOAL}

DIRS = ['up', 'right', 'down', 'left']
VEC  = {'up': (0,-1), 'right': (1,0), 'down': (0,1), 'left': (-1,0)}
OPP  = {'left':'right', 'right':'left', 'up':'down', 'down':'up'}

def load_map(path: str):
    grid, start, spawns = [], None, []
    ri = 0
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            row = list(map(int, line.split('#')[0].split()))
            for x, v in enumerate(row):
                if v in {3, 6}:
                    start, row[x] = (x, ri), TILE_FLOOR
                elif v == TILE_ENEMY:
                    spawns.append((x, ri))
                    row[x] = TILE_FLOOR
            grid.append(row)
            ri += 1
    return grid, start, spawns


def tile_at(grid, x: int, y: int) -> int:
    if 0 <= y < len(grid) and 0 <= x < len(grid[y]):
        return grid[y][x]
    return TILE_HOLE


def initial_enemy_dir(grid, ex: int, ey: int) -> str:
    """Samma logik som i game.py: x-led prioriteras, annars neråt."""
    if tile_at(grid, ex-1, ey) in WALKABLE or tile_at(grid, ex+1, ey) in WALKABLE:
        return 'left'
    return 'down'

def move_enemies(enemies: tuple, grid) -> tuple:
    """Flyttar varje fiende ett steg – exakt samma logik som i game.py."""
    result = []
    for ex, ey, ed in enemies:
        dx, dy = VEC[ed]
        nx, ny = ex+dx, ey+dy
        if tile_at(grid, nx, ny) in WALKABLE:
            result.append((nx, ny, ed))
        else:
            ed2 = OPP[ed]
            dx, dy = VEC[ed2]
            nx, ny = ex+dx, ey+dy
            if tile_at(grid, nx, ny) in WALKABLE:
                result.append((nx, ny, ed2))
            else:
                result.append((ex, ey, ed))
    return tuple(result)

def apply_action(action: str, rx, ry, rd, has_key, doors, enemies, grid):
    if action == 'turn_left':
        new_rd = DIRS[(DIRS.index(rd) - 1) % 4]
        new_enemies = move_enemies(enemies, grid)
        return rx, ry, new_rd, has_key, doors, new_enemies, False

    if action == 'turn_right':
        new_rd = DIRS[(DIRS.index(rd) + 1) % 4]
        new_enemies = move_enemies(enemies, grid)
        return rx, ry, new_rd, has_key, doors, new_enemies, False

    dx, dy = VEC[rd]
    nx, ny = rx + dx, ry + dy

    t = tile_at(grid, nx, ny) if (nx, ny) not in doors else TILE_FLOOR

    if t == TILE_HOLE:
        new_enemies = move_enemies(enemies, grid)
        if any(ex == rx and ey == ry for ex, ey, _ in new_enemies):
            return None
        return rx, ry, rd, has_key, doors, new_enemies, False

    if t == TILE_DOOR:
        if not has_key:
            return None   # låst, ingen nyckel
        doors = doors | frozenset([(nx, ny)])

    rx, ry = nx, ny

    if tile_at(grid, rx, ry) == TILE_KEY and not has_key:
        has_key = True

    new_enemies = move_enemies(enemies, grid)

    if any(ex == rx and ey == ry for ex, ey, _ in new_enemies):
        return None   # fångad

    won = (tile_at(grid, rx, ry) == TILE_GOAL)
    return rx, ry, rd, has_key, doors, new_enemies, won


#  BFS
def bfs(grid, start, spawns) -> list | None:
    """Returnerar kortaste lista av actions som vinner, eller None."""
    e0 = tuple((x, y, initial_enemy_dir(grid, x, y)) for x, y in spawns)
    s0 = (*start, 'right', False, frozenset(), e0)

    visited = {s0}
    queue   = deque([(s0, [])])

    while queue:
        (rx, ry, rd, key, doors, enemies), path = queue.popleft()

        for action in ('forward', 'turn_left', 'turn_right'):
            result = apply_action(action, rx, ry, rd, key, doors, enemies, grid)
            if result is None:
                continue

            nrx, nry, nrd, nkey, ndoors, nenemies, won = result
            new_path = path + [action]

            if won:
                return new_path

            ns = (nrx, nry, nrd, nkey, ndoors, nenemies)
            if ns not in visited:
                visited.add(ns)
                queue.append((ns, new_path))

    return None

def compress(moves: list, max_reps: int = 9):
    """
    Dynamsik programmering.
    dp[i]  = minsta antal cmd_queue-objekt för moves[0:i]
    ch[i]  = valet som ledde till dp[i]
    """
    n = len(moves)
    INF = 10**9
    dp  = [INF] * (n + 1)
    ch  = [None] * (n + 1)
    dp[0] = 0

    for i in range(1, n + 1):
        if dp[i-1] + 1 < dp[i]:
            dp[i] = dp[i-1] + 1
            ch[i] = ('D', i - 1)

        for b in range(1, i):
            for k in range(2, max_reps + 1):
                start = i - k * b
                if start < 0:
                    break
                body = moves[start:start + b]
                if all(moves[start + r*b : start + (r+1)*b] == body
                       for r in range(1, k)):
                    cost = dp[start] + b + 1
                    if cost < dp[i]:
                        dp[i] = cost
                        ch[i] = ('L', start, b, k)

    return dp[n], ch


def reconstruct(moves: list, ch: list, n: int) -> list:
    """Återskapa cmd_queue-listan (som strängar) från choice-arrayen."""
    segments = []
    i = n
    while i > 0:
        c = ch[i]
        if c[0] == 'D':
            segments.append([moves[c[1]]])
            i -= 1
        else:
            _, start, b, k = c
            body = moves[start:start + b]
            segments.append([f'[x{k}'] + body + [']'])
            i = start

    result = []
    for seg in reversed(segments):
        result.extend(seg)
    return result

SYM = {'forward': 'F', 'turn_left': '<', 'turn_right': '>'}

TILE_ICONS = {
    TILE_HOLE:  '  ',
    TILE_FLOOR: '░░',
    TILE_GOAL:  '★ ',
    TILE_KEY:   '⚷ ',
    TILE_DOOR:  '▪ ',
    TILE_ENEMY: '☠ ',
}

def print_map(grid, start, spawns):
    tiles = [row[:] for row in grid]
    for ex, ey in spawns:
        tiles[ey][ex] = TILE_ENEMY
    print("  ┌" + "──" * len(tiles[0]) + "┐")
    for y, row in enumerate(tiles):
        line = "  │"
        for x, v in enumerate(row):
            if (x, y) == start:
                line += '► '
            else:
                line += TILE_ICONS.get(v, '? ')
        print(line + "│")
    print("  └" + "──" * len(tiles[0]) + "┘")
    print(f"  Förklaring:  ► start  ░░ golv  ★ mål  ☠ fiende  ⚷ nyckel  ▪ dörr")

def format_program(program: list) -> str:
    lines  = []
    depth  = 0
    indent = "  "
    for item in program:
        sym = SYM.get(item, item)
        if item.startswith('['):
            lines.append(indent * depth + sym)
            depth += 1
        elif item == ']':
            depth -= 1
            lines.append(indent * depth + sym)
        else:
            lines.append(indent * depth + sym)
    return '\n'.join(lines)

def count_items(program: list) -> int:
    return len(program)

def main():
    print("=" * 56)
    print("  MAP SOLVER  –  CODATRAIL")
    print("=" * 56)

    grid, start, spawns = load_map(MAP_FILE)

    print(f"\nKarta: {MAP_FILE}   Start: {start}   Fiender: {spawns}\n")
    print_map(grid, start, spawns)

    print("\nSöker")
    raw = bfs(grid, start, spawns)

    if raw is None:
        print("  ✗ Ingen lösning hittades!")
        return

    raw_syms = [SYM.get(m, m) for m in raw]
    print(f"  ✓ Kortaste råsekvens  ({len(raw)} steg):")
    print(f"    {' '.join(raw_syms)}")

    print("\n[2/2] Komprimerar med loopar (DP)...")
    cost, ch   = compress(raw)
    program    = reconstruct(raw, ch, len(raw))
    prog_syms  = [SYM.get(p, p) for p in program]

    saving = len(raw) - cost
    print(f"  ✓ Optimalt program  ({cost} instruktioner, sparar {saving} jämfört med inga loopar):")
    print(f"    {' '.join(prog_syms)}")

    print("\n  Steg-för-steg (indenterat):")
    for line in format_program(program).splitlines():
        print("    " + line)

    loops = [(p, i) for i, p in enumerate(program) if isinstance(p, str) and p.startswith('[')]
    print(f"\n  Loopar använda: {len(loops)}")
    for lbl, _ in loops:
        print(f"    {lbl}")
    print(f"\n  Totalt antal instruktioner: {cost}")
    print("=" * 56)


if __name__ == '__main__':
    main()