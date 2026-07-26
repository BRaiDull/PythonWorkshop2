"""main.py -- entry point. Owns the title/game-over screens and the
level progression; the actual gameplay lives in screens/gameplay.py.
"""

from enum import Enum, auto

import pygame

import config as cfg
from screens.gameplay import play_level


class Screen(Enum):
    TITLE = auto()
    PLAYING = auto()
    GAME_OVER = auto()
    VICTORY = auto()


LAST_LEVEL = 3


class Game:
    def __init__(self) -> None:
        pygame.init()
        self.surface = pygame.display.set_mode((cfg.SCREEN_W, cfg.SCREEN_H))
        pygame.display.set_caption("Arkanoid")
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.Font(None, 70)
        self.body_font = pygame.font.Font(None, 40)

        self.screen_state = Screen.TITLE
        self.current_level = 1
        self.alive = True

    def run(self) -> None:
        while self.alive:
            self.surface.fill(cfg.COLOR_BLACK)

            if self.screen_state is Screen.TITLE:
                self._tick_title()
            elif self.screen_state is Screen.PLAYING:
                self._tick_playing()
            else:
                self._tick_end_screen()

            pygame.display.flip()
            self.clock.tick(cfg.TARGET_FPS)

        pygame.quit()

    # -- individual screens -----------------------------------------------
    def _tick_title(self) -> None:
        self._draw_centered("ARKANOID", self.title_font, cfg.SCREEN_H // 2 - 50)
        self._draw_centered("Press SPACE to Start", self.body_font, cfg.SCREEN_H // 2 + 20)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.alive = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.current_level = 1
                self.screen_state = Screen.PLAYING

    def _tick_playing(self) -> None:
        outcome = play_level(self.surface, self.clock, self.current_level)

        if outcome == "next_level":
            self.current_level += 1
            self.screen_state = Screen.VICTORY if self.current_level > LAST_LEVEL else Screen.PLAYING
        elif outcome == "game_over":
            self.screen_state = Screen.GAME_OVER
        elif outcome == "quit":
            self.alive = False

    def _tick_end_screen(self) -> None:
        message = "GAME OVER" if self.screen_state is Screen.GAME_OVER else "YOU WIN!"
        self._draw_centered(message, self.title_font, cfg.SCREEN_H // 2 - 20)
        self._draw_centered("Press SPACE for Title Screen", self.body_font, cfg.SCREEN_H // 2 + 30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.alive = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                self.screen_state = Screen.TITLE

    # -- helpers -----------------------------------------------------------
    def _draw_centered(self, text: str, font: pygame.font.Font, y: int) -> None:
        surf = font.render(text, True, cfg.COLOR_WHITE)
        rect = surf.get_rect(center=(cfg.SCREEN_W // 2, y))
        self.surface.blit(surf, rect)


if __name__ == "__main__":
    Game().run()
