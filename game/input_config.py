import pygame

KEY_CMDS = {
    pygame.K_UP:    ('forward',     'FW', None),
    pygame.K_LEFT:  ('turn_left',   'ROT<', None),
    pygame.K_RIGHT: ('turn_right',  'ROT>', None),
}

KEY_RUN   = pygame.K_r
KEY_UNDO  = pygame.K_BACKSPACE 
KEY_RESET = pygame.K_ESCAPE   

# Desktop test keys for the three physical Pi buttons:
# F1 = up/minus/undo, F2 = confirm, F3 = down/plus/reset.
KEY_PI_1 = pygame.K_F1
KEY_PI_2 = pygame.K_F2
KEY_PI_3 = pygame.K_F3
KEY_LOOP_DEC = pygame.K_j

KEY_CLEAR = pygame.K_DELETE
KEY_LOOP  = pygame.K_l 
KEY_REMOVE__LOOP = pygame.K_u
