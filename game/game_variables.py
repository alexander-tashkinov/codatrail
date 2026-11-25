TILE       = 80
PANEL_H    = 205
FPS        = 60
STEP_DELAY = 0.50
MAX_CMDS   = 50

TILE_WALL  = 0 
TILE_FLOOR = 1
TILE_GOAL  = 2  
TILE_START = 6   
TILE_KEY   = 4   
TILE_DOOR  = 5   
TILE_ENEMY  = 7
TILE_TIMED = 8
TILE_MOVING_H = 9   # horizontal (right/left)
TILE_MOVING_V = 10  # vertical (up/down)

BG           = ( 10,  10,  20)
WALL         = ( 18,  18,  30)
FLOOR        = (100,  68,  32)
FLOOR_TOP    = (145, 100,  55)
GOAL_COLOR   = ( 25,  50, 165)
GOAL_TOP     = ( 55, 155, 255)
KEY_FLOOR    = (110,  78,  42)
KEY_ICON     = (220, 180,  20)
KEY_SHINE    = (255, 230,  80)
DOOR_BG      = ( 60,  30,  10)
DOOR_BORDER  = (150,  80,  20)
DOOR_STRIPE  = (110,  55,  15)
PANEL_BG     = ( 20,  20,  38)
PANEL_LINE   = ( 70,  70, 100)
C_WHITE      = (230, 230, 245)
C_GRAY       = ( 85,  85, 108)
C_YELLOW     = (255, 210,  35)
C_GREEN      = ( 50, 205,  70)
C_RED        = (210,  50,  50)
C_ORANGE     = (255, 135,  25)
C_BLACK      = (  0,   0,   0)
C_PROMPT     = (255, 200,  80)

CMD_NORMAL   = ( 42,  42,  65)
CMD_ACTIVE   = ( 65, 100, 168)
CMD_OUTLINE  = ( 80,  80, 115)
LOOP_BG      = ( 28,  60,  36)
LOOP_BORDER  = ( 55, 170,  65)
LOOP_BRACKET = ( 60, 210,  80)
LOOP_BKT_BG  = ( 20,  55,  28)

# Difficulty levels
DIFF_EASY   = 'easy'
DIFF_NORMAL = 'normal'
DIFF_HARD   = 'hard'

# Ghost preview colours (RGBA for SRCALPHA surfaces)
GHOST_ROBOT_FILL  = (100, 180, 255, 155)
GHOST_ROBOT_LINE  = (200, 230, 255, 190)
GHOST_ENEMY_FILL  = (220, 100, 100, 140)
GHOST_ENEMY_LINE  = (255, 180, 180, 160)

CMD_STRIPE = {
    'forward':    (255, 190,  50),
    'turn_left':  ( 80, 200, 255),
    'turn_right': ( 80, 200, 255),
    'loop_open':  ( 60, 210,  80),
    'loop_close': ( 60, 210,  80),
}