import smbus2
import time

ADDR = 0x12
bus = smbus2.SMBus(1)

# Tune later
THRESHOLD = 350

# Direction constants
DIR_UP = "UP"
DIR_LEFT = "LEFT"
DIR_RIGHT = "RIGHT"
DIR_CENTER = "CENTER"


class BMM150Joystick:
    def __init__(self):
        self.last_direction = DIR_CENTER
        self.init_sensor()

    def init_sensor(self):
        # Power on
        bus.write_byte_data(ADDR, 0x4B, 0x01)
        time.sleep(0.1)

        # Normal mode
        bus.write_byte_data(ADDR, 0x4C, 0x00)

    def read_raw(self):
        data = bus.read_i2c_block_data(ADDR, 0x42, 6)

        x = (data[1] << 5) | (data[0] >> 3)
        y = (data[3] << 5) | (data[2] >> 3)

        # Signed conversion
        if x > 4095:
            x -= 8192

        if y > 4095:
            y -= 8192

        return x, y

    def get_direction(self):
        x, y = self.read_raw()

        # Deadzone check
        if abs(x) < THRESHOLD and abs(y) < THRESHOLD:
            return DIR_CENTER

        # Determine dominant axis
        if abs(x) > abs(y):
            return DIR_RIGHT if x > 0 else DIR_LEFT
        else:
            # If Y is dominant, check positive (UP) vs negative (DOWN)
            return DIR_UP if y > 0 else "DOWN" 
