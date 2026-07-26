"""game/level.py -- turns a levels/*.txt grid into Block objects."""

from __future__ import annotations

import config as cfg
from game.objects import Block


def build_level(level_number: int) -> list[Block]:
    """Reads levels/level<N>.txt and returns the full brick layout,
    including the surrounding invisible walls.
    """
    path = cfg.LEVELS_DIR / f"level{level_number}.txt"
    with path.open(encoding="utf-8") as handle:
        grid_lines = [line.strip() for line in handle if line.strip()]

    blocks: list[Block] = []
    for row_index, line in enumerate(grid_lines):
        for col_index, token in enumerate(line.split()):
            if token == ".":
                continue
            if token.isdigit() and int(token) in (0, 1, 2):
                blocks.append(Block(col_index, row_index, int(token)))

    blocks.extend(_boundary_walls())
    return blocks


def _boundary_walls() -> list[Block]:
    """Invisible hp=-1 blocks framing the play area so the ball bounces
    off the sides/top without any special-case collision code.
    """
    walls: list[Block] = []
    row_span = (cfg.SCREEN_H - cfg.HUD_HEIGHT) // cfg.BLOCK_H + 2

    for col in range(cfg.BOARD_COLS):
        walls.append(Block(col, -1, -1))

    for row in range(-1, row_span):
        walls.append(Block(-1, row, -1))
        walls.append(Block(cfg.BOARD_COLS, row, -1))

    return walls
