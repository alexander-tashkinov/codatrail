from gpiozero import Button
from signal import pause

confirm = Button(23, pull_up=False)
undo = Button(24, pull_up=False)
reset = Button(25, pull_up=False)

confirm.when_pressed = lambda: print("CONFIRM")
undo.when_pressed = lambda: print("UNDO")
reset.when_pressed = lambda: print("RESET")

pause()