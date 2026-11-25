<p align="center"><img src="web/public/codatrail_text_logo.png.png" alt="CodaTrail" width="420"></p>

# CodaTrail

**An educational programming game: guide a robot through a maze by building a sequence of commands with physical tiles and buttons on a Raspberry Pi. Progress and scores sync to a web app through Firebase.**

CodaTrail teaches the basics of programming (sequences, loops and debugging) without a keyboard. The player places magnetic command tiles that the Raspberry Pi reads with a magnetometer, builds a movement sequence, runs it and watches the robot try to reach the goal while avoiding enemies. On the web app the player logs in, picks a colour and difficulty, and follows their progress, stars and high scores in real time.

Group project (six students) at KTH, spring 2026.

## How it works

```
┌──────────────┐   uid / session    ┌──────────────┐   results, progress   ┌──────────────┐
│   Web app    │ ─────────────────▶ │   Firebase   │ ◀───────────────────── │ Raspberry Pi │
│ (Vue + Vite) │ ◀───── realtime ── │  Firestore   │ ── player data ──────▶ │ game (Python)│
└──────────────┘                    └──────────────┘                        └──────────────┘
```

1. The player logs in on the web app (Firebase Authentication), which writes a session to `gameSessions/{uid}`.
2. The game on the Raspberry Pi picks up the session and loads the player's saved data: levels, high scores, stars and current level.
3. The player completes a level on the Pi.
4. The Pi writes score, stars and new progress back to Firestore.
5. The web app updates automatically through realtime listeners.

The web app uses Firebase Auth like any browser client. The Pi is not a browser, so it authenticates with a Firebase **service account** through the Admin SDK.

## Features

**Game (`game/`)**
- Grid-based maze levels and tutorial levels loaded from text files
- Command sequences with **loops**, undo and reset
- Enemies that move each step, selectable difficulty, and a "ghost" preview of the robot's direction
- Physical input: three GPIO buttons and a **BMM150 magnetometer** that detects magnetic command tiles; keyboard fallback for development
- Level solver used to check that maps are solvable

**Web app (`web/`)**
- Sign up and log in, username and robot colour
- Level selection, difficulty and tutorial
- Profile with progress, stars and scores, updated in real time

## Tech stack

| Part | Technology |
|---|---|
| Game | Python, Pygame |
| Hardware | Raspberry Pi, gpiozero (buttons), smbus2 + BMM150 magnetometer (I²C) |
| Web | Vue 3 (JSX), Vue Router, Vite, Model–View–Presenter |
| Backend | Firebase Authentication, Cloud Firestore, Firebase Admin SDK, Firebase Hosting |

## My contribution

- **Raspberry Pi ↔ Firebase integration** (`game/firebase_bridge.py`): reading the active session, loading player data, writing results and progress back, and handling timeouts
- **Web app foundation:** authentication, the model structure (`GameSessionModel`, Firestore model) and the realtime listener on the home page
- **Difficulty selection** in the game and on the web, and documentation/comments

## Run it

**Game**
```bash
cd game
pip install -r requirements.txt
python game.py
```
On a normal computer the keyboard replaces the Pi buttons (`F1`/`F2`/`F3`). See [`game/CONTROLS.md`](game/CONTROLS.md). Syncing with Firebase requires a service account key file in `game/`, which is **not** part of this repository.

**Web app**
```bash
cd web
npm install
npm run dev
```

## Team

Developed together with Noah Windelhed, Hedvig V. L., Sofia Mohamed, Masuma Alizadeh and B-Night.
