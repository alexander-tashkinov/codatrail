import os
import math
import pygame
from game_variables import *

COLOR_MAP = {
    "red":    (255, 107, 107),
    "blue":   (96,  180, 255),
    "green":  (52,  211, 153),
    "yellow": (255, 217,  61),
    "purple": (167, 139, 250),
    "orange": (255, 142,  83),
}

"""Ritfunktioner för spelet. Inga logiska delar här, bara att rita saker på skärmen utifrån spelets tillstånd."""

def get_reset_button_rect(grid_rows: int, grid_cols: int) -> pygame.Rect:
    W  = grid_cols * TILE
    py = grid_rows * TILE
    return pygame.Rect(W - 132, py + 12, 118, 34)

def _floor_tile(surf, rect):
    pygame.draw.rect(surf, FLOOR, rect)
    pygame.draw.line(surf, FLOOR_TOP, rect.topleft, rect.topright,   3)
    pygame.draw.line(surf, FLOOR_TOP, rect.topleft, rect.bottomleft, 3)
    pygame.draw.rect(surf, C_BLACK, rect, 1)


def draw_grid(surf, grid, sfont, timed_tiles, step_count):
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            rect = pygame.Rect(x * TILE, y * TILE, TILE, TILE)

            if v == TILE_WALL:
                pygame.draw.rect(surf, WALL, rect)

            if (x, y) in timed_tiles:
                tile = timed_tiles[(x, y)]
                period = tile["period"]
                on_time = tile["on_time"]

                cycle_pos = step_count % period
                active = cycle_pos < on_time

                if active:
                    _floor_tile(surf, rect)
                    remaining = on_time - cycle_pos
                    color = C_WHITE
                else:
                    pygame.draw.rect(surf, WALL, rect)  # hole/wall look
                    remaining = period - cycle_pos
                    color = C_RED

                txt = sfont.render(str(remaining), True, color)
                surf.blit(txt, txt.get_rect(center=rect.center))

            elif v == TILE_WALL:
                pygame.draw.rect(surf, WALL, rect)

            elif v == TILE_FLOOR:
                _floor_tile(surf, rect)

            elif v == TILE_KEY:
                _floor_tile(surf, rect)
                cx, cy = rect.centerx, rect.centery
                pygame.draw.circle(surf, KEY_ICON,  (cx - 8, cy - 6), 10, 0)
                pygame.draw.circle(surf, KEY_SHINE, (cx - 8, cy - 6), 10, 2)
                pygame.draw.circle(surf, FLOOR,     (cx - 8, cy - 6),  5, 0)
                pygame.draw.line(surf, KEY_ICON,  (cx - 1, cy - 6), (cx + 18, cy - 6), 5)
                pygame.draw.line(surf, KEY_ICON,  (cx + 14, cy - 6), (cx + 14, cy + 2), 4)
                pygame.draw.line(surf, KEY_ICON,  (cx + 10, cy - 6), (cx + 10, cy + 2), 4)

            elif v == TILE_DOOR:
                pygame.draw.rect(surf, DOOR_BG, rect)
                for dy in range(0, TILE, 20):
                    pygame.draw.line(surf, DOOR_STRIPE,
                                     (rect.x, rect.y + dy),
                                     (rect.right, rect.y + dy), 2)
                pygame.draw.rect(surf, DOOR_BORDER, rect, 3)
                lx, ly = rect.centerx - 8, rect.centery - 6
                pygame.draw.rect(surf, KEY_ICON, (lx, ly + 8, 16, 12), border_radius=2)
                pygame.draw.arc(surf, KEY_ICON,
                                pygame.Rect(lx + 2, ly, 12, 14),
                                0, math.pi, 3)

            elif v == TILE_GOAL:
                pygame.draw.rect(surf, GOAL_COLOR, rect)
                pygame.draw.line(surf, FLOOR_TOP, rect.topleft, rect.topright,   3)
                pygame.draw.line(surf, FLOOR_TOP, rect.topleft, rect.bottomleft, 3)
                pygame.draw.rect(surf, C_BLACK, rect, 1)
                s = sfont.render('★', True, GOAL_TOP)
                surf.blit(s, s.get_rect(center=rect.center))
                glow = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
                glow.fill((100, 200, 255, 45))
                surf.blit(glow, rect.topleft)


def draw_robot(surf, robot):
    cx  = robot.x * TILE + TILE // 2
    cy  = robot.y * TILE + TILE // 2
    rad = TILE // 3 - 2
    ang_map = {'right': 0, 'up': math.pi / 2,
               'left': math.pi, 'down': 3 * math.pi / 2}
    ang = ang_map[robot.direction]
    color = COLOR_MAP.get(getattr(robot, 'color', 'orange'), C_ORANGE)
    pygame.draw.circle(surf, (5, 5, 15),  (cx + 3, cy + 4), rad)
    pygame.draw.circle(surf, color,    (cx, cy), rad)
    pygame.draw.circle(surf, C_BLACK,     (cx, cy), rad, 2)
    tip = (int(cx + rad * 0.92 * math.cos(ang)),
           int(cy - rad * 0.92 * math.sin(ang)))
    pygame.draw.line(surf, C_BLACK, (cx, cy), tip, 4)
    for side in (-140, 140):
        a2   = ang + math.radians(side)
        wing = (int(tip[0] + 9 * math.cos(a2)),
                int(tip[1] - 9 * math.sin(a2)))
        pygame.draw.line(surf, C_BLACK, tip, wing, 3)
    if robot.has_key:
        pygame.draw.circle(surf, KEY_ICON,  (cx + rad - 4, cy - rad + 4), 6)
        pygame.draw.circle(surf, KEY_SHINE, (cx + rad - 4, cy - rad + 4), 6, 2)


def draw_enemies(surf, enemies):
    ENEMY_COLOR  = (220,  30,  30)
    ENEMY_SHADOW = (100,   0,   0)
    ARROW_COLOR  = (255, 200, 200)
    ang_map = {'right': 0, 'up': math.pi / 2,
               'left': math.pi, 'down': 3 * math.pi / 2}
    for enemy in enemies:
        cx  = enemy.x * TILE + TILE // 2
        cy  = enemy.y * TILE + TILE // 2
        rad = TILE // 3 - 2
        ang = ang_map[enemy.direction]
        pygame.draw.circle(surf, ENEMY_SHADOW, (cx + 3, cy + 4), rad)
        pygame.draw.circle(surf, ENEMY_COLOR,  (cx, cy), rad)
        pygame.draw.circle(surf, C_BLACK,       (cx, cy), rad, 2)
        tip = (int(cx + rad * 0.92 * math.cos(ang)),
               int(cy - rad * 0.92 * math.sin(ang)))
        pygame.draw.line(surf, ARROW_COLOR, (cx, cy), tip, 4)
        for side in (-140, 140):
            a2   = ang + math.radians(side)
            wing = (int(tip[0] + 9 * math.cos(a2)),
                    int(tip[1] - 9 * math.sin(a2)))
            pygame.draw.line(surf, ARROW_COLOR, tip, wing, 3)


def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines = []
    current_line = ""

    for word in words:
        test_line = current_line + (" " if current_line else "") + word
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines

def _draw_arrow_head(surf, tip, direction, color, size=6, width=3):
    tx, ty = tip
    if direction == 'up':
        left = (tx - size, ty + size)
        right = (tx + size, ty + size)
    elif direction == 'right':
        left = (tx - size, ty - size)
        right = (tx - size, ty + size)
    else:
        left = (tx + size, ty - size)
        right = (tx + size, ty + size)
    pygame.draw.line(surf, color, tip, left, width)
    pygame.draw.line(surf, color, tip, right, width)


def _draw_command_icon(surf, name, rect, color):
    cx, cy = rect.center
    top = rect.y + 10
    bottom = rect.bottom - 12
    left = rect.x + 12
    right = rect.right - 12

    if name == 'forward':
        pygame.draw.line(surf, color, (cx, bottom), (cx, top + 5), 4)
        _draw_arrow_head(surf, (cx, top), 'up', color)
    elif name == 'turn_right':
        arc_rect = pygame.Rect(rect.x + 10, rect.y + 4, rect.width - 20, rect.height - 8)
        pygame.draw.arc(surf, color, arc_rect, math.radians(120), math.radians(320), 4)
        tip = (
            int(cx + arc_rect.width * 0.33),
            int(cy + arc_rect.height * 0.18),
        )
        _draw_arrow_head(surf, tip, 'right', color)
    elif name == 'turn_left':
        arc_rect = pygame.Rect(rect.x + 10, rect.y + 4, rect.width - 20, rect.height - 8)
        pygame.draw.arc(surf, color, arc_rect, math.radians(220), math.radians(60), 4)
        tip = (
            int(cx - arc_rect.width * 0.33),
            int(cy + arc_rect.height * 0.18),
        )
        _draw_arrow_head(surf, tip, 'left', color)


def _command_title(name, extra=None):
    if name == 'forward':
        return 'FWD'
    if name == 'turn_left':
        return 'LEFT'
    if name == 'turn_right':
        return 'RIGHT'
    if name == 'loop_open':
        if isinstance(extra, int):
            return f'LOOP x{extra}'
        return 'LOOP'
    if name == 'loop_close':
        return 'END'
    return name.upper()


def _draw_command_block(surf, rect, name, sfont, active=False, inside_loop=False, extra=None, selected=False):
    if name == 'loop_open':
        bg, bdr, bdr_w = LOOP_BKT_BG, LOOP_BRACKET, 2
        title = _command_title(name, extra)
        text_color = LOOP_BRACKET
    elif name == 'loop_close':
        bg, bdr, bdr_w = LOOP_BKT_BG, LOOP_BRACKET, 2
        title = _command_title(name, extra)
        text_color = LOOP_BRACKET
    else:
        if active:
            bg, bdr, bdr_w = CMD_ACTIVE, C_YELLOW, 2
        elif selected:
            bg, bdr, bdr_w = (74, 83, 120), C_YELLOW, 2
        elif inside_loop:
            bg, bdr, bdr_w = LOOP_BG, LOOP_BORDER, 2
        else:
            bg, bdr, bdr_w = CMD_NORMAL, CMD_OUTLINE, 1
        title = _command_title(name, extra)
        text_color = C_YELLOW if active or selected else C_WHITE

    pygame.draw.rect(surf, bg, rect, border_radius=10)
    pygame.draw.rect(surf, bdr, rect, bdr_w, border_radius=10)
    stripe = CMD_STRIPE.get(name, C_WHITE)
    pygame.draw.rect(surf, stripe, (rect.x + 3, rect.y + 3, rect.width - 6, 5), border_radius=3)

    if name in ('forward', 'turn_left', 'turn_right'):
        icon_rect = pygame.Rect(rect.x + 4, rect.y + 6, rect.width - 8, 24)
        _draw_command_icon(surf, name, icon_rect, text_color)
        lbl = sfont.render(title, True, text_color)
        surf.blit(lbl, lbl.get_rect(center=(rect.centerx, rect.bottom - 12)))
    else:
        lbl = sfont.render(title, True, text_color)
        surf.blit(lbl, lbl.get_rect(center=rect.center))


def draw_panel(surf, show_cmds, active_first,
               font, sfont, message, state,
               grid_rows, grid_cols, robot_has_key, loop_count=1,
               selected_cmd=None,
               is_tutorial=False, tutorial_message=""):

    W  = grid_cols * TILE
    py = grid_rows * TILE

    pygame.draw.rect(surf, PANEL_BG,   (0, py, W, PANEL_H))
    pygame.draw.line(surf, PANEL_LINE, (0, py), (W, py), 2)

    surf.blit(font.render("PROGRAM:", True, C_WHITE), (14, py + 10))

    key_text  = "KEY: ✓" if robot_has_key else "KEY: –"
    key_color = C_YELLOW if robot_has_key else C_GRAY
    ks = font.render(key_text, True, key_color)
    surf.blit(ks, (W - ks.get_width() - 14, py + 10))

    reset_rect = get_reset_button_rect(grid_rows, grid_cols)
    pygame.draw.rect(surf, C_ORANGE, reset_rect, border_radius=6)
    pygame.draw.rect(surf, C_BLACK,  reset_rect, 2, border_radius=6)
    reset_lbl = sfont.render("RESET", True, C_BLACK)
    surf.blit(reset_lbl, reset_lbl.get_rect(center=reset_rect.center))

    menu_rect = pygame.Rect(reset_rect.left - 100, reset_rect.top, 86, reset_rect.height)
    pygame.draw.rect(surf, PANEL_LINE, menu_rect, border_radius=6)
    pygame.draw.rect(surf, C_GRAY,    menu_rect, 2, border_radius=6)
    menu_lbl = sfont.render("M = MENU", True, C_WHITE)
    surf.blit(menu_lbl, menu_lbl.get_rect(center=menu_rect.center))

    preview_y = py + 42
    preview_rect = pygame.Rect(14, preview_y, 116, 64)
    pygame.draw.rect(surf, PANEL_LINE, preview_rect, 1, border_radius=10)
    current_lbl = sfont.render("CURRENT", True, C_GRAY)
    surf.blit(current_lbl, (preview_rect.x + 8, preview_rect.y - 16))

    if selected_cmd is not None:
        name, _, extra = selected_cmd
        _draw_command_block(surf, preview_rect, name, sfont, selected=True, extra=extra)
    else:
        pygame.draw.rect(surf, CMD_NORMAL, preview_rect, border_radius=10)
        pygame.draw.rect(surf, CMD_OUTLINE, preview_rect, 1, border_radius=10)
        run_lbl = sfont.render("NO TILE", True, C_WHITE)
        run_sub = sfont.render("CONFIRM RUN", True, C_YELLOW)
        surf.blit(run_lbl, run_lbl.get_rect(center=(preview_rect.centerx, preview_rect.centery - 9)))
        surf.blit(run_sub, run_sub.get_rect(center=(preview_rect.centerx, preview_rect.centery + 13)))

    BOX     = 60
    GAP     = 66
    seq_x0  = preview_rect.right + 18
    ROW_MAX = max(1, (W - seq_x0 - 14) // GAP)
    inside_loop = False

    for i, (name, _label, extra) in enumerate(show_cmds):
        row_i = i // ROW_MAX
        col_i = i  % ROW_MAX
        bx    = seq_x0 + col_i * GAP
        by    = py + 44 + row_i * (BOX + 8)
        is_active = active_first and i == 0

        if name == 'loop_open':
            inside_loop    = True
        _draw_command_block(
            surf,
            pygame.Rect(bx, by, BOX, BOX),
            name,
            sfont,
            active=is_active,
            inside_loop=inside_loop,
            extra=extra,
        )
        if name == 'loop_close':
            inside_loop = False

    #desperat försök att få den att displaya tutorial message även när awaiting loop count
    if is_tutorial and tutorial_message and state == 'awaiting_loop_count':
        tut_surf = font.render(tutorial_message, True, C_WHITE)
        surf.blit(tut_surf, (14, py + PANEL_H - 56))

    if state == 'awaiting_loop_count':
        prompt = f"  UNDO/F1 = -1  |  RESET/F3 = +1  |  Loop count: {loop_count}  |  CONFIRM/F2 = confirm"
        p_surf = font.render(prompt, True, C_BLACK)
        p_rect = p_surf.get_rect(topleft=(14, py + PANEL_H - 90))
        pygame.draw.rect(surf, C_PROMPT, p_rect.inflate(12, 6), border_radius=5)
        surf.blit(p_surf, p_rect)
    elif message:
        col = (C_GREEN if any(w in message for w in ("Grattis", "vann", "klarade"))
           else C_RED if any(w in message for w in
                             ("ramlade", "hal", "låst", "fiende", "fångad"))
           else C_WHITE)

        max_width = W - 28  # padding
        lines = wrap_text(message, font, max_width)

        for i, line in enumerate(lines):
            text_surf = font.render(line, True, col)
            surf.blit(text_surf, (14, py + PANEL_H - 70 + i * 24))

    surf.blit(sfont.render(
        "Tile + CONFIRM/F2 = add  |  Empty + CONFIRM/F2 = run  |  UNDO/F1 = undo  |  RESET/F3 = reset",
        True, C_GRAY), (14, py + PANEL_H - 22))

ITEM_H = 56
LIST_Y = 160

def draw_menu(surf, map_titles: list, selected: int,
              font, sfont, title_font, W: int, H: int):
    
    surf.fill(BG)
    
    title_surf = title_font.render("CODATRAIL", True, C_ORANGE)
    surf.blit(title_surf, title_surf.get_rect(centerx=W // 2, y=28))
    
    sub = sfont.render("Choose a level to play", True, C_GRAY)
    surf.blit(sub, sub.get_rect(centerx=W // 2, y=86))
    
    pygame.draw.line(surf, PANEL_LINE, (40, 112), (W - 40, 112), 1)

    # how many items fit between header and footer
    FOOTER_H = 74
    LIST_START = 120
    LIST_END = H - FOOTER_H
    VISIBLE_H = LIST_END - LIST_START
    ITEM_H_SMALL = 44  # smaller than before to fit more

    # scroll so selected is always visible
    max_visible = VISIBLE_H // ITEM_H_SMALL
    scroll_offset = max(0, selected - max_visible + 1)

    for i, title in enumerate(map_titles):
        draw_i = i - scroll_offset
        if draw_i < 0 or draw_i >= max_visible:
            continue  # skip items outside visible area

        y = LIST_START + draw_i * ITEM_H_SMALL
        is_sel = (i == selected)
        item_rect = pygame.Rect(30, y, W - 60, ITEM_H_SMALL - 4)

        if is_sel:
            pygame.draw.rect(surf, CMD_ACTIVE, item_rect, border_radius=8)
            pygame.draw.rect(surf, C_ORANGE,   item_rect, 2, border_radius=8)
        else:
            pygame.draw.rect(surf, PANEL_BG,   item_rect, border_radius=8)
            pygame.draw.rect(surf, PANEL_LINE, item_rect, 1, border_radius=8)

        arrow_col = C_YELLOW if is_sel else PANEL_BG
        surf.blit(font.render("►", True, arrow_col), (44, y + 10))

        # show tutorial tag
        is_tut = 'tutorial' in map_titles[i].lower() or 'tutorial' in available_maps[i].lower() if False else False
        name_col = C_WHITE if 'TUTORIAL' in title.upper() else (C_YELLOW if is_sel else C_WHITE)
        surf.blit(font.render(title, True, name_col), (80, y + 10))

        num_surf = sfont.render(f"{'Tutorial' if 'TUTORIAL' in title.upper() else f'Level {i + 1}'}", True, C_GRAY)
        surf.blit(num_surf, (item_rect.right - num_surf.get_width() - 14, y + 12))

    # scroll indicators
    if scroll_offset > 0:
        surf.blit(sfont.render("▲ more above", True, C_GRAY),
                  (W // 2 - 40, LIST_START - 16))
    if scroll_offset + max_visible < len(map_titles):
        surf.blit(sfont.render("▼ more below", True, C_GRAY),
                  (W // 2 - 40, LIST_END + 2))

    pygame.draw.line(surf, PANEL_LINE, (40, H - 74), (W - 40, H - 74), 1)

    for j, txt in enumerate([
        "↑ / ↓  Navigate     Enter / click  Choose level",
        "F11  Full screen          M  Menu (from game)",
    ]):
        s = sfont.render(txt, True, C_GRAY)
        surf.blit(s, s.get_rect(centerx=W // 2, y=H - 60 + j * 22))
_DIFF_ITEMS = [
    ('Easy',   C_GREEN,  'Ghost preview of final position'),
    ('Intermediate', C_YELLOW, 'Direction indicator in lower corner'),
    ('Advanced',   C_RED,    'No clues!'),
]
_DIFF_ITEM_H = 74
_DIFF_Y      = 148


def draw_difficulty_screen(surf, selected: int,
                           font, sfont, title_font,
                           W: int, H: int, map_name: str):
    surf.fill(BG)

    title_surf = title_font.render("Difficulty", True, C_ORANGE)
    surf.blit(title_surf, title_surf.get_rect(centerx=W // 2, y=24))

    sub = sfont.render(f"Level: {map_name}", True, C_GRAY)
    surf.blit(sub, sub.get_rect(centerx=W // 2, y=80))

    pygame.draw.line(surf, PANEL_LINE, (40, 106), (W - 40, 106), 1)

    for i, (name, col, desc) in enumerate(_DIFF_ITEMS):
        y         = _DIFF_Y + i * _DIFF_ITEM_H
        is_sel    = (i == selected)
        item_rect = pygame.Rect(30, y - 4, W - 60, _DIFF_ITEM_H - 8)

        if is_sel:
            pygame.draw.rect(surf, CMD_ACTIVE, item_rect, border_radius=8)
            pygame.draw.rect(surf, col,        item_rect, 2, border_radius=8)
        else:
            pygame.draw.rect(surf, PANEL_BG,   item_rect, border_radius=8)
            pygame.draw.rect(surf, PANEL_LINE, item_rect, 1, border_radius=8)

        arrow_col = C_YELLOW if is_sel else PANEL_BG
        surf.blit(font.render("►", True, arrow_col), (44, y + 14))

        name_surf = font.render(name, True, col if is_sel else C_WHITE)
        surf.blit(name_surf, (80, y + 10))

        desc_surf = sfont.render(desc, True, C_WHITE if is_sel else C_GRAY)
        surf.blit(desc_surf, (80, y + 38))

    pygame.draw.line(surf, PANEL_LINE, (40, H - 74), (W - 40, H - 74), 1)

    for j, txt in enumerate([
        "↑ / ↓  Choose difficulty",
        "Enter  Start     ESC / M  back to level select",
    ]):
        s = sfont.render(txt, True, C_GRAY)
        surf.blit(s, s.get_rect(centerx=W // 2, y=H - 60 + j * 22))


def diff_item_rect(i: int, W: int) -> pygame.Rect:
    return pygame.Rect(30, _DIFF_Y + i * _DIFF_ITEM_H - 4, W - 60, _DIFF_ITEM_H - 8)


def diff_item_at(pos, W: int):
    for i in range(3):
        if diff_item_rect(i, W).collidepoint(pos):
            return i
    return None

def _ghost_agent(surf, x, y, direction, fill_rgba, line_rgba):
    """Rita ett halvtransparent spöke på rutnätscell (x, y)."""
    ghost = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    cx, cy = TILE // 2, TILE // 2
    rad    = TILE // 3 - 2
    ang_map = {'right': 0, 'up': math.pi / 2,
               'left': math.pi, 'down': 3 * math.pi / 2}
    ang = ang_map[direction]
    pygame.draw.circle(ghost, fill_rgba, (cx, cy), rad)
    pygame.draw.circle(ghost, line_rgba, (cx, cy), rad, 2)
    tip = (int(cx + rad * 0.92 * math.cos(ang)),
           int(cy - rad * 0.92 * math.sin(ang)))
    pygame.draw.line(ghost, line_rgba, (cx, cy), tip, 4)
    for side in (-140, 140):
        a2   = ang + math.radians(side)
        wing = (int(tip[0] + 9 * math.cos(a2)),
                int(tip[1] - 9 * math.sin(a2)))
        pygame.draw.line(ghost, line_rgba, tip, wing, 3)
    surf.blit(ghost, (x * TILE, y * TILE))


def draw_ghost_robot(surf, robot):
    _ghost_agent(surf, robot.x, robot.y, robot.direction,
                 GHOST_ROBOT_FILL, GHOST_ROBOT_LINE)


def draw_ghost_enemies(surf, enemies):
    for e in enemies:
        _ghost_agent(surf, e.x, e.y, e.direction,
                     GHOST_ENEMY_FILL, GHOST_ENEMY_LINE)


def draw_direction_indicator(surf, direction: str,
                             grid_rows: int, grid_cols: int, sfont):
    """Liten kompass nere till höger i panelen – visar slutriktning."""
    W   = grid_cols * TILE
    py  = grid_rows * TILE
    sz  = 58
    x   = W - sz - 12
    y   = py + PANEL_H - sz - 30
    cx  = x + sz // 2
    cy  = y + sz // 2

    pygame.draw.circle(surf, (25, 25, 48), (cx, cy), sz // 2)
    pygame.draw.circle(surf, PANEL_LINE,   (cx, cy), sz // 2, 2)

    ang_map = {'right': 0, 'up': math.pi / 2,
               'left': math.pi, 'down': 3 * math.pi / 2}
    ang = ang_map[direction]
    rad = sz // 2 - 9
    tip = (int(cx + rad * math.cos(ang)),
           int(cy - rad * math.sin(ang)))
    pygame.draw.line(surf, C_ORANGE, (cx, cy), tip, 5)
    for side in (-140, 140):
        a2   = ang + math.radians(side)
        wing = (int(tip[0] + 9 * math.cos(a2)),
                int(tip[1] - 9 * math.sin(a2)))
        pygame.draw.line(surf, C_ORANGE, tip, wing, 3)

    lbl = sfont.render("Current direction", True, C_GRAY)
    surf.blit(lbl, lbl.get_rect(centerx=cx, y=y - 16))
