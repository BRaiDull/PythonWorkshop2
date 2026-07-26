# PyGame Arkanoid

A brick-breaker built with pygame: control a bar at the bottom of the
screen, bounce a sphere into blocks, collect drops, clear 3 levels.

## Requirements

You'll need:

1. Git
2. Python 3 for your system
3. Python venv (installs with Python)

To check, run:

1. `git -v` -- checks your git install.
2. `python3 --version` -- checks your Python. 3.11+ is recommended; older
   3.x versions likely work too, but aren't guaranteed.

## Installation and local run

1. Get the code into a local folder (clone or unzip).
2. `cd` into the project folder.
3. Create a virtual env: `python3 -m venv env`
4. Activate it:
   - macOS/Linux: `source env/bin/activate`
   - Windows (PowerShell): `.\env\Scripts\Activate.ps1`
5. You should see `(env)` in your prompt once it's active.
6. Install dependencies: `pip install -r requirements.txt`
7. Run it: `python3 main.py`

You should see an "Arkanoid" window with a title screen.

## Controls

- **Left / Right arrows** -- move the bar
- **Space** -- start the game / return to the title screen
- **F** -- fire the laser (only while the laser drop is active)

## Project layout

```
main.py                title screen, game-over/victory screen, level flow
config.py               all tunable constants (sizes, speeds, colors...)
game/
  objects.py            Bar, Block, Sphere, Drop, Beam classes
  level.py               reads levels/*.txt into Block objects
screens/
  gameplay.py            LevelRunner: runs a single level to completion
levels/
  level1.txt, level2.txt, level3.txt   brick layouts (grid of 0/1/2/.)
assets/                  sound effects + music
```

## Notes on this version

This is a refactor of the original project: modules and classes were
renamed and reorganized (e.g. `settings.py` -> `config.py`,
`entities.py` -> `objects.py`, the single big game loop function was
turned into a `LevelRunner` class), and one small bug was fixed --
the laser used to destroy indestructible (`hp == 0`) blocks; now it
correctly ignores them, same as the ball does. Gameplay, level data,
and assets are unchanged.
