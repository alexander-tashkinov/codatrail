class Enemy:
    """Rörlig fiende. Håller reda på position, riktning och ursprungsläge."""

    def __init__(self, x: int, y: int, direction: str):
        self.x          = x
        self.y          = y
        self.direction  = direction
        self._start_x   = x
        self._start_y   = y
        self._start_dir = direction

    _DELTA = {
        'left':  (-1,  0),
        'right': ( 1,  0),
        'up':    ( 0, -1),
        'down':  ( 0,  1),
    }
    _OPPOSITE = {
        'left': 'right', 'right': 'left',
        'up':   'down',  'down':  'up',
    }

    def delta(self):
        return self._DELTA[self.direction]

    def reverse(self):
        self.direction = self._OPPOSITE[self.direction]

    def reset(self):
        self.x         = self._start_x
        self.y         = self._start_y
        self.direction = self._start_dir