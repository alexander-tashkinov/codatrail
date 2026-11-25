# CodaTrail Controls

## Input Overview

The GPIO branch uses three physical buttons plus the BMM150 sensor.

Button roles are consistent across the game. `F1`, `F2`, and `F3` are the desktop test keys for the three Pi buttons.

- B1 / `F1` = back, up, minus, undo
- B2 / `F2` = confirm, select, add, run
- B3 / `F3` = next, down, plus, reset
- B1 + B3 = menu shortcut

Current GPIO pins:

- GPIO `25` = Button 1
- GPIO `24` = Button 2
- GPIO `23` = Button 3

Sensor directions:

- `UP` = forward
- `LEFT` = rotate left
- `RIGHT` = rotate right
- `DOWN` = loop tile
- `CENTER` = loop fallback while calibrating the tile
- `NONE` = no selected step

The sensor is used for profile-code input and gameplay step selection. Menus are navigated with the buttons, not with the sensor.

## Profile Code Screen

State: `profile_key_input`

Sensor directions write the Firebase profile code:

- `UP` = `F`
- `LEFT` = `L`
- `RIGHT` = `R`

Buttons:

- B1 / `F1` = delete last character
- B2 / `F2` = open local level menu without Firebase
- B3 / `F3` = clear profile code

## Local Level Menu

State: `menu`

Menu navigation uses buttons:

- B1 / `F1` = move selection up
- B2 / `F2` = choose level
- B3 / `F3` = move selection down

## Difficulty Menu

State: `difficulty_select`

Difficulty navigation uses the same button order:

- B1 / `F1` = move selection up
- B2 / `F2` = start level
- B3 / `F3` = move selection down
- B1 + B3 = back to level menu

## Gameplay

State: `idle`

The selected step is shown in the `CURRENT` block. The sensor only selects a step. B2 confirms what is selected.

Pi example:

1. Put the step tile on the sensor, for example `UP`.
2. Press B2.
3. `FWD` is added to the sequence.

Gameplay buttons:

- B1 / `F1` = undo last command
- B2 / `F2` with selected direction = add selected step
- B2 / `F2` with no selected step = run sequence
- B3 / `F3` = reset level
- Loop tile + B2 / `F2` = opens or closes a loop

## Loop Count

State: `awaiting_loop_count`

Loop count uses the same order:

- B1 / `F1` = decrease loop count
- B2 / `F2` = confirm loop count
- B3 / `F3` = increase loop count

Loop count can go down to `0`. Confirming `0` cancels the loop and returns to gameplay or tutorial.

## Tutorial

State: `tutorial`

Tutorial uses the same model as gameplay:

- Selected direction + B2 / `F2` = add that command
- No selected direction + B2 / `F2` = run when the tutorial asks for run
- B1 / `F1` = undo
- B3 / `F3` = reset
- Loop tile + B2 / `F2` = handles loop actions

## Running / Lost / Won

States: `running`, `lost`, `won`

Controls:

- B3 / `F3` = reset
- B1 + B3 returns to the profile-code screen when the game is not running
