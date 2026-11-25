class Robot:
    DIRECTIONS = ['up', 'right', 'down', 'left']

    VECTORS = {
        'up':    ( 0, -1),
        'right': ( 1,  0),
        'down':  ( 0,  1),
        'left':  (-1,  0),
    }

    def __init__(self, x: int, y: int, direction: str = 'right', color: str = 'orange'):
        self.x = x
        self.y = y
        self.direction = direction
        self.has_key   = False          # bär roboten nyckeln?
        self.color = color

        # Spara startläge
        self._start_x   = x
        self._start_y   = y
        self._start_dir = direction
        self._start_color = color

    def turn_left(self):
        i = self.DIRECTIONS.index(self.direction)
        self.direction = self.DIRECTIONS[(i - 1) % 4]

    def turn_right(self):
        i = self.DIRECTIONS.index(self.direction)
        self.direction = self.DIRECTIONS[(i + 1) % 4]

    def peek_forward(self) -> tuple[int, int]:
        dx, dy = self.VECTORS[self.direction]
        return self.x + dx, self.y + dy

    def step_forward(self):
        dx, dy = self.VECTORS[self.direction]
        self.x += dx
        self.y += dy

    def reset(self):
        self.x         = self._start_x
        self.y         = self._start_y
        self.direction = self._start_dir
        self.has_key   = False
        self.color     = self._start_color

    def __repr__(self):
        return (f"Robot(x={self.x}, y={self.y}, "f"dir={self.direction!r}, key={self.has_key})")
