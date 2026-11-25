from bmm150joystick import BMM150Joystick
import time

joy = BMM150Joystick()

print("Testing joystick...")

while True:

    event = joy.get_direction_event()

    if event:
        print(event)

    time.sleep(0.05)