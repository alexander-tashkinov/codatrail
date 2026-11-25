import json
import time

from bmm150joystick import BMM150Joystick

joy = BMM150Joystick()

print("=== JOYSTICK CALIBRATION ===")
print("Place each magnetic tile when prompted.")
print()

directions = ["UP", "RIGHT", "DOWN", "LEFT", "LOOP"]
calibration = {}

for direction in directions:

    input(f"Place {direction} tile and press ENTER...")

    print("Sampling...")
    time.sleep(1)

    samples_x = []
    samples_y = []

    for _ in range(50):

        x, y = joy.read_mag()
        samples_x.append(x)
        samples_y.append(y)

        time.sleep(0)

    avg_x = sum(samples_x) / len(samples_x)
    avg_y = sum(samples_y) / len(samples_y)

    calibration[direction] = {
        "x": avg_x,
        "y": avg_y
    }

    print(f"{direction} saved:")
    print(f"X = {avg_x:.1f}")
    print(f"Y = {avg_y:.1f}")
    print()

with open("joystick_calibration.json", "w") as f:
    json.dump(calibration, f, indent=4)

print("Calibration saved!")