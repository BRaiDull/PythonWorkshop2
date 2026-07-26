"""config.py -- central configuration for the game.

Pure data, no game logic lives here. Tweak values to reshape
the game (bigger board, faster ball, rarer drops, etc).
"""

from pathlib import Path

# --- Filesystem layout --------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
LEVELS_DIR = ROOT_DIR / "levels"

# --- Window & timing ------------------------------------------------------
SCREEN_W, SCREEN_H = 800, 600
TARGET_FPS = 60

# --- Board geometry ---------------------------------------------------------
BLOCK_W, BLOCK_H = 60, 20
HUD_HEIGHT = 60        # space reserved at the top for score/lives text
BOARD_MARGIN = 40      # left/right margin before bricks start

BOARD_COLS = (SCREEN_W - 2 * BOARD_MARGIN) // BLOCK_W
BOARD_RIGHT_EDGE = BOARD_MARGIN + BOARD_COLS * BLOCK_W

# --- Bar (paddle) & Sphere (ball) --------------------------------------------
BAR_W, BAR_H = 100, 12
BAR_SPEED = 7

SPHERE_RADIUS = 8
SPHERE_SPEED_X = 4
SPHERE_SPEED_Y = -5
SPIN_FACTOR = 0.8
SPHERE_SPEED_X_CAP = 8

# --- Drops (power-ups) -------------------------------------------------------
DROP_CHANCE = 0.3
DROP_KINDS = ["grow", "shrink", "beam", "life", "haste", "slow"]
DROP_EFFECT_FRAMES = 600  # how long a timed drop stays active

# --- Particles / trail -------------------------------------------------------
TRAIL_LEN = 6
BURST_PARTICLES = 10
PARTICLE_TTL = (12, 24)
PARTICLE_SPEED = (1.5, 4.0)
PARTICLE_GRAVITY = 0.15
PARTICLE_CAP = 200

# --- Palette ------------------------------------------------------------------
COLOR_BLACK = (0, 0, 0)
COLOR_WHITE = (255, 255, 255)
COLOR_RED = (255, 0, 0)
COLOR_ORANGE = (255, 165, 0)
COLOR_GRAY = (128, 128, 128)
COLOR_DARK_GRAY = (60, 60, 60)
COLOR_YELLOW = (255, 255, 0)
COLOR_GREEN = (0, 255, 0)
COLOR_CYAN = (0, 255, 255)
COLOR_MAGENTA = (255, 0, 255)

BAR_COLOR = COLOR_CYAN
SPHERE_COLOR = COLOR_WHITE

# Block toughness -> color. -1 is the invisible arena wall, 0 is an
# indestructible block, 1/2 are destructible blocks with that many hits left.
BLOCK_COLORS = {
    2: COLOR_ORANGE,
    1: COLOR_RED,
    0: COLOR_GRAY,
    -1: COLOR_DARK_GRAY,
}
