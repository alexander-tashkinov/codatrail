try:
    from gpiozero import Button

except ImportError:

    Button = None


class _DummyButton:

    is_pressed = False


def _make_button(pin):

    if Button is None:

        return _DummyButton()

    try:

        return Button(pin, pull_up=False)

    except Exception as exc:

        print(f"GPIO button {pin} unavailable, using dummy button: {exc}")

        return _DummyButton()


# GPIO pins
CONFIRM_PIN = 23
UNDO_PIN = 24
RESET_PIN = 25


# Buttons
confirm_btn = _make_button(CONFIRM_PIN)
undo_btn = _make_button(UNDO_PIN)
reset_btn = _make_button(RESET_PIN)


class ButtonManager:

    def __init__(self):

        self.last_confirm = False
        self.last_undo = False
        self.last_reset = False

        self.menu_triggered = False

    def update(self):

        events = []

        confirm_now = confirm_btn.is_pressed
        undo_now = undo_btn.is_pressed
        reset_now = reset_btn.is_pressed

        # -------------------------
        # MENU combo
        # -------------------------

        if undo_now and reset_now:

            if not self.menu_triggered:

                events.append("MENU")

                self.menu_triggered = True

        else:

            self.menu_triggered = False

            # -------------------------
            # Normal buttons
            # -------------------------

            if confirm_now and not self.last_confirm:

                events.append("CONFIRM")

            if undo_now and not self.last_undo:

                events.append("UNDO")

            if reset_now and not self.last_reset:

                events.append("RESET")

        # Save previous states
        self.last_confirm = confirm_now
        self.last_undo = undo_now
        self.last_reset = reset_now

        return events