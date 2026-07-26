"""game/objects.py -- every moving/drawable thing in the game lives here.

Bar     -- the player-controlled paddle
Block   -- a single brick (or an invisible wall segment when hp == -1)
Sphere  -- the ball
Drop    -- a falling power-up capsule
Beam    -- a laser bolt fired by the bar
"""

from __future__ import annotations

import random

import pygame

import config as cfg

pygame.font.init()
_DROP_FONT = pygame.font.Font(None, 20)


class Bar:
    """The player's paddle. Moves left/right along the bottom of the board."""

    def __init__(self) -> None:
        self.base_width = cfg.BAR_W
        self.width = self.base_width
        self.rect = pygame.Rect(0, 0, self.width, cfg.BAR_H)
        self.rect.midbottom = (cfg.SCREEN_W // 2, cfg.SCREEN_H - 20)
        self.dx = 0

        # frames remaining for each timed effect; 0 == inactive
        self._effect_clock = {"grow": 0, "shrink": 0, "beam": 0}
        self.can_fire = False

    def reset(self) -> None:
        self.width = self.base_width
        self.rect.width = self.width
        self.rect.midbottom = (cfg.SCREEN_W // 2, cfg.SCREEN_H - 20)
        self.can_fire = False
        for key in self._effect_clock:
            self._effect_clock[key] = 0

    def handle_input(self, keys) -> None:
        self.dx = 0
        if keys[pygame.K_LEFT]:
            self.dx = -cfg.BAR_SPEED
        elif keys[pygame.K_RIGHT]:
            self.dx = cfg.BAR_SPEED

        self.rect.x += self.dx
        self.rect.left = max(self.rect.left, cfg.BOARD_MARGIN)
        self.rect.right = min(self.rect.right, cfg.BOARD_RIGHT_EDGE)

        self._tick_effects()

    def apply_drop(self, kind: str) -> None:
        if kind == "grow":
            if self._effect_clock["grow"] <= 0:
                self._resize_to(150)
            self._effect_clock["grow"] = cfg.DROP_EFFECT_FRAMES
        elif kind == "shrink":
            if self._effect_clock["shrink"] <= 0:
                self._resize_to(60)
            self._effect_clock["shrink"] = cfg.DROP_EFFECT_FRAMES
        elif kind == "beam":
            self.can_fire = True
            self._effect_clock["beam"] = cfg.DROP_EFFECT_FRAMES

    def _resize_to(self, new_width: int) -> None:
        mid = self.rect.centerx
        self.width = new_width
        self.rect.width = new_width
        self.rect.centerx = mid

    def _tick_effects(self) -> None:
        for key in ("grow", "shrink"):
            if self._effect_clock[key] <= 0:
                continue
            self._effect_clock[key] -= 1
            if self._effect_clock[key] <= 0:
                mid = self.rect.centerx
                self.width = self.base_width
                self.rect.width = self.width
                self.rect.centerx = mid

        if self._effect_clock["beam"] > 0:
            self._effect_clock["beam"] -= 1
            if self._effect_clock["beam"] <= 0:
                self.can_fire = False

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, cfg.BAR_COLOR, self.rect, border_radius=5)


class Block:
    """A single cell of the level grid.

    hp == -1  -> invisible arena boundary
    hp == 0   -> indestructible block (shrugs off ball AND laser hits)
    hp == 1/2 -> destructible, breaks after that many hits
    """

    def __init__(self, col: int, row: int, hp: int) -> None:
        self.hp = hp
        self.color = cfg.BLOCK_COLORS[hp]
        self.rect = pygame.Rect(
            cfg.BOARD_MARGIN + col * cfg.BLOCK_W,
            cfg.HUD_HEIGHT + row * cfg.BLOCK_H,
            cfg.BLOCK_W,
            cfg.BLOCK_H,
        )

    @property
    def indestructible(self) -> bool:
        return self.hp <= 0

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.color, self.rect)
        pygame.draw.rect(surface, cfg.COLOR_DARK_GRAY, self.rect, 2)

    def absorb_hit(self):
        """Reduce hp by one hit; return a drop kind if the block just died."""
        if self.hp <= 0:
            return None
        self.hp -= 1
        if self.hp > 0:
            self.color = cfg.BLOCK_COLORS[self.hp]
            return None
        if random.random() < cfg.DROP_CHANCE:
            return random.choice(list(Drop.KINDS.keys()))
        return None


class Sphere:
    """The ball."""

    def __init__(self, x: int, y: int) -> None:
        self.radius = cfg.SPHERE_RADIUS
        self.rect = pygame.Rect(x - self.radius, y - self.radius, 2 * self.radius, 2 * self.radius)
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self._base_dx = cfg.SPHERE_SPEED_X
        self._base_dy = cfg.SPHERE_SPEED_Y
        self.dx = float(self._base_dx)
        self.dy = float(self._base_dy)

        self._haste_clock = 0
        self._slow_clock = 0
        self.is_hasted = False
        self.is_slowed = False

    def reset(self, x: int, y: int) -> None:
        self.rect.center = (x, y)
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.dx = float(self._base_dx) * random.choice((1, -1))
        self.dy = float(self._base_dy)
        self.is_hasted = False
        self.is_slowed = False
        self._haste_clock = 0
        self._slow_clock = 0

    def apply_drop(self, kind: str) -> None:
        if kind == "haste" and not self.is_hasted:
            self.dx *= 1.5
            self.dy *= 1.5
            self.is_hasted = True
            self._haste_clock = cfg.DROP_EFFECT_FRAMES
        elif kind == "slow" and not self.is_slowed:
            self.dx *= 0.6
            self.dy *= 0.6
            self.is_slowed = True
            self._slow_clock = cfg.DROP_EFFECT_FRAMES

    def step(self) -> None:
        if self.is_hasted:
            self._haste_clock -= 1
            if self._haste_clock <= 0:
                self.dx /= 1.5
                self.dy /= 1.5
                self.is_hasted = False

        if self.is_slowed:
            self._slow_clock -= 1
            if self._slow_clock <= 0:
                self.dx /= 0.6
                self.dy /= 0.6
                self.is_slowed = False

        self.pos_x += self.dx
        self.pos_y += self.dy
        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.circle(surface, cfg.SPHERE_COLOR, self.rect.center, self.radius)


class Drop:
    """A falling capsule that grants the bar/sphere a temporary effect."""

    KINDS = {
        "grow": {"color": (60, 60, 255), "glyph": "E", "label": "PADDLE EXTEND"},
        "beam": {"color": (255, 60, 60), "glyph": "L", "label": "LASER CANNONS"},
        "life": {"color": (255, 105, 180), "glyph": "1", "label": "EXTRA LIFE"},
        "shrink": {"color": (148, 0, 211), "glyph": "K", "label": "PADDLE SHRINK"},
        "haste": {"color": (255, 69, 0), "glyph": "F", "label": "BALL SPEED UP"},
        "slow": {"color": (0, 191, 255), "glyph": "D", "label": "BALL SPEED DOWN"},
    }

    def __init__(self, x: int, y: int, kind: str) -> None:
        self.rect = pygame.Rect(x, y, 30, 15)
        self.fall_speed = 3
        self.kind = kind
        self.color = self.KINDS[kind]["color"]
        self.glyph = self.KINDS[kind]["glyph"]

    @property
    def label(self) -> str:
        return self.KINDS[self.kind]["label"]

    def step(self) -> None:
        self.rect.y += self.fall_speed

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.color, self.rect, border_radius=3)
        glyph_surf = _DROP_FONT.render(self.glyph, True, cfg.COLOR_WHITE)
        surface.blit(glyph_surf, glyph_surf.get_rect(center=self.rect.center))


class Beam:
    """A laser bolt fired upward from the bar."""

    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, 4, 12)
        self.color = cfg.COLOR_YELLOW
        self.rise_speed = -8

    def step(self) -> None:
        self.rect.y += self.rise_speed

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.color, self.rect)
