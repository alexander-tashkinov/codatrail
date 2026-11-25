import time
import os
import json
import math
ADDR = 0x12
# Kolla om vi kör på en Raspberry Pi
if not (os.path.exists('/dev/i2c-1') and os.access('/dev/i2c-1', os.R_OK )):
    print("Ingen I2C-hårdvara hittades. Använder Dummy-SMBus.")
    class MockSMBus:
        def __init__(self, bus): pass
        def read_byte_data(self, addr, reg): return 0
        def write_byte_data(self, addr, reg, val): pass
        def read_i2c_block_data(self, addr, reg, length): return [0] * length
        def close(self): pass
    bus = MockSMBus(1)
else:
    import smbus2
    bus = smbus2.SMBus(1)

THRESHOLD = 1000

DIR_UP = "UP"
DIR_LEFT = "LEFT"
DIR_RIGHT = "RIGHT"
DIR_DOWN = "DOWN"
DIR_CENTER = "LOOP"


class BMM150Joystick:

    def __init__(self):

        # INIT
        bus.write_byte_data(ADDR, 0x4B, 0x01)
        time.sleep(0.1)
        bus.write_byte_data(ADDR, 0x4C, 0x00)

        self.last_direction = DIR_CENTER

        try:

         with open("hardware/joystick_calibration.json") as f:
            self.calibration = json.load(f)

            print("Loaded joystick calibration.")

        except Exception:

            self.calibration = None

            print("No calibration file found.")

    def read_mag(self):

        data = bus.read_i2c_block_data(ADDR, 0x42, 6)

        x = (data[1] << 5) | (data[0] >> 3)
        y = (data[3] << 5) | (data[2] >> 3)

        if x > 4095:
            x -= 8192

        if y > 4095:
            y -= 8192

        return x, y

    def get_direction(self):
            # Brusfilter: sänkt till 100 för att matcha dina låga värden
            NO_MAGNET_THRESHOLD = 700

            x, y = self.read_mag()
            strength = abs(x) + abs(y)

            print(f"Raw X: {x}, Raw Y: {y}, Strength: {strength}")
            if strength < NO_MAGNET_THRESHOLD:
                return "NONE"

            if self.calibration is None: # Var förut CENTER, d
                return "NONE"

            # Vi sparar alla resultat i en lista för att kunna jämföra dem
            results = []

            for direction, vec in self.calibration.items():
                dx = x - vec["x"]
                dy = y - vec["y"]
                dist = math.sqrt(dx * dx + dy * dy)
                results.append((dist, direction))

            # Sortera listan så att den med minst avstånd (bäst matchning) hamnar först
            results.sort()

            best_dist, best_dir = results[0]
            second_best_dist, second_best_dir = results[1]

            # --- FELMARGINALEN ---
            # Eftersom dina värden (t.ex. UP -181 och RIGHT -171) bara skiljer 10 enheter,
            # sätter vi en marginal här. Om skillnaden är mindre än 5, så är det för osäkert.
            # Du kan ändra siffran 5 här under om den fortfarande gissar fel.
            MARGIN = 5 
            
            if (second_best_dist - best_dist) < MARGIN:
                # För nära för att avgöra säkert
                return "NONE"

            return best_dir

    def get_direction_event(self):
            x, y = self.read_mag()
            best_match = "NONE"
            
            # Sätt en gräns här (t.ex. 40-60). 
            # Om avståndet (min_dist) är större än detta, räknas det som "NONE".
            min_dist = 300

            for direction, coords in self.calibration.items():
                dist = ((x - coords['x'])**2 + (y - coords['y'])**2)**0.5
                if dist < min_dist:
                    min_dist = dist
                    best_match = direction
            
            # Om ingen magnet är tillräckligt nära (min_dist förblir 50), 
            # returneras "NONE" istället för det som råkar ligga närmast.
            return best_match