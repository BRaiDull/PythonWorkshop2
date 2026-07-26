"""screens/gameplay.py -- runs a single level from start to finish."""

from __future__ import annotations

import pygame

import config as cfg
from game.objects import Bar, Beam, Block, Drop, Sphere
from game.level import build_level


def _quiet_sound(*_args, **_kwargs):
    """Fallback used when an audio file can't be loaded (e.g. no mixer
    device available). Keeps the game playable without sound.
    """
    class _Silent:
        def play(self):
            pass

    return _Silent()


def _load_sound(name: str):
    try:
        return pygame.mixer.Sound(str(cfg.ASSETS_DIR / name))
    except pygame.error:
        return _quiet_sound()


def _start_soundtrack() -> None:
    try:
        pygame.mixer.music.load(str(cfg.ASSETS_DIR / "music.mp3"))
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


def _resolve_bounce(sphere: Sphere, box: pygame.Rect) -> None:
    """Bounces `sphere` off whichever face of `box` it overlaps the least,
    i.e. the face it most likely just crossed.
    """
    push_top = sphere.rect.bottom - box.top
    push_bottom = box.bottom - sphere.rect.top
    push_left = sphere.rect.right - box.left
    push_right = box.right - sphere.rect.left

    smallest = min(push_top, push_bottom, push_left, push_right)

    if smallest == push_top and sphere.dy > 0:
        sphere.rect.bottom = box.top
        sphere.dy *= -1
    elif smallest == push_bottom and sphere.dy < 0:
        sphere.rect.top = box.bottom
        sphere.dy *= -1
    elif smallest == push_left and sphere.dx > 0:
        sphere.rect.right = box.left
        sphere.dx *= -1
    elif smallest == push_right and sphere.dx < 0:
        sphere.rect.left = box.right
        sphere.dx *= -1


class LevelRunner:
    """Owns and drives everything needed to play one level.

    Call .play() and read the returned string to know what should
    happen next: 'next_level', 'game_over', or 'quit'.
    """

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, level_number: int) -> None:
        self.screen = screen
        self.clock = clock
        self.level_number = level_number

        self.hit_sfx = _load_sound("hit.mp3")
        self.drop_sfx = _load_sound("bonus.mp3")
        self.beam_sfx = _load_sound("laser.mp3")
        _start_soundtrack()

        self.bar = Bar()
        self.blocks = build_level(level_number)
        self.sphere = Sphere(cfg.SCREEN_W // 2, cfg.SCREEN_H - 60)

        self.drops: list[Drop] = []
        self.beams: list[Beam] = []
        self.score = 0
        self.lives = 3

        self.hud_font = pygame.font.Font(None, 36)
        self.toast_font = pygame.font.Font(None, 28)
        self.toast_text = ""
        self.toast_ttl = 0

        self.background = self._render_background()

    # -- setup -----------------------------------------------------------
    def _render_background(self) -> pygame.Surface:
        surface = pygame.Surface((cfg.SCREEN_W, cfg.SCREEN_H))
        for y in range(cfg.SCREEN_H):
            t = y / cfg.SCREEN_H
            r = int(10 + t * 20)
            g = int(5 + t * 15)
            b = int(30 + t * 40)
            pygame.draw.line(surface, (r, g, b), (0, y), (cfg.SCREEN_W, y))
        return surface

    # -- main loop ---------------------------------------------------------
    def play(self) -> str:
        while True:
            outcome = self._handle_events()
            if outcome:
                return outcome

            self._update()

            outcome = self._check_round_end()
            if outcome:
                return outcome

            self._draw()
            pygame.display.flip()
            self.clock.tick(cfg.TARGET_FPS)

    # -- per-frame steps -----------------------------------------------------
    def _handle_events(self) -> str | None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "quit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_f and self.bar.can_fire:
                self._fire_beams()
        return None

    def _fire_beams(self) -> None:
        self.beams.append(Beam(self.bar.rect.centerx - 15, self.bar.rect.top))
        self.beams.append(Beam(self.bar.rect.centerx + 15, self.bar.rect.top))
        self.beam_sfx.play()

    def _update(self) -> None:
        self.bar.handle_input(pygame.key.get_pressed())
        self.sphere.step()

        self.score += self._resolve_sphere_vs_blocks()
        self._resolve_sphere_vs_bar()
        self._check_ball_lost()
        self._update_drops()
        self._update_beams()

    def _resolve_sphere_vs_blocks(self) -> int:
        hit_index = self.sphere.rect.collidelist([b.rect for b in self.blocks])
        if hit_index == -1:
            return 0

        block = self.blocks[hit_index]
        _resolve_bounce(self.sphere, block.rect)
        self.sphere.pos_x = float(self.sphere.rect.x)
        self.sphere.pos_y = float(self.sphere.rect.y)

        if block.hp == -1:  # arena boundary, nothing else to do
            return 0

        self.hit_sfx.play()
        drop_kind = block.absorb_hit()
        if block.hp > 0:
            return 0

        self.blocks.remove(block)
        if drop_kind:
            self.drops.append(Drop(block.rect.centerx, block.rect.centery, drop_kind))
        return 10

    def _resolve_sphere_vs_bar(self) -> None:
        if not (self.sphere.rect.colliderect(self.bar.rect) and self.sphere.dy > 0):
            return
        _resolve_bounce(self.sphere, self.bar.rect)
        offset = (self.sphere.rect.centerx - self.bar.rect.centerx) / (self.bar.rect.width / 2)
        cap = cfg.SPHERE_SPEED_X_CAP
        self.sphere.dx = max(-cap, min(cap, offset * cap))
        self.sphere.pos_x = float(self.sphere.rect.x)
        self.sphere.pos_y = float(self.sphere.rect.y)
        self.hit_sfx.play()

    def _check_ball_lost(self) -> None:
        if self.sphere.rect.top <= cfg.SCREEN_H:
            return
        self.lives -= 1
        self.sphere.reset(cfg.SCREEN_W // 2, cfg.SCREEN_H - 60)
        self.bar.reset()

    def _update_drops(self) -> None:
        for drop in self.drops[:]:
            drop.step()
            if drop.rect.top > cfg.SCREEN_H:
                self.drops.remove(drop)
            elif self.bar.rect.colliderect(drop.rect):
                self._collect_drop(drop)

    def _collect_drop(self, drop: Drop) -> None:
        self.toast_text = drop.label
        self.toast_ttl = 120
        if drop.kind == "life":
            self.lives += 1
        else:
            self.bar.apply_drop(drop.kind)
            self.sphere.apply_drop(drop.kind)
        self.drop_sfx.play()
        self.drops.remove(drop)

    def _update_beams(self) -> None:
        for beam in self.beams[:]:
            beam.step()
            if beam.rect.bottom < 0:
                self.beams.remove(beam)
                continue
            self._resolve_beam_vs_blocks(beam)

    def _resolve_beam_vs_blocks(self, beam: Beam) -> None:
        for block in self.blocks[:]:
            if block.indestructible:  # walls and hp=0 blocks shrug it off
                continue
            if not beam.rect.colliderect(block.rect):
                continue
            self.blocks.remove(block)
            if beam in self.beams:
                self.beams.remove(beam)
            self.score += 10
            self.hit_sfx.play()
            break

    def _check_round_end(self) -> str | None:
        if self.lives <= 0:
            pygame.mixer.music.stop()
            return "game_over"
        if not any(b.hp > 0 for b in self.blocks):
            pygame.mixer.music.stop()
            return "next_level"
        return None

    # -- rendering -----------------------------------------------------------
    def _draw(self) -> None:
        self.screen.blit(self.background, (0, 0))

        for block in self.blocks:
            block.draw(self.screen)
        self.bar.draw(self.screen)
        self.sphere.draw(self.screen)
        for drop in self.drops:
            drop.draw(self.screen)
        for beam in self.beams:
            beam.draw(self.screen)

        self._draw_hud()

    def _draw_hud(self) -> None:
        score_surf = self.hud_font.render(f"Score: {self.score}", True, cfg.COLOR_WHITE)
        self.screen.blit(score_surf, (10, 10))

        lives_surf = self.hud_font.render(f"Lives: {self.lives}", True, cfg.COLOR_WHITE)
        self.screen.blit(lives_surf, (cfg.SCREEN_W - lives_surf.get_width() - 10, 10))

        level_surf = self.hud_font.render(f"Level: {self.level_number}", True, cfg.COLOR_WHITE)
        self.screen.blit(level_surf, (cfg.SCREEN_W // 2 - level_surf.get_width() // 2, 10))

        if self.toast_ttl > 0:
            self.toast_ttl -= 1
            toast_surf = self.toast_font.render(self.toast_text, True, cfg.COLOR_YELLOW)
            rect = toast_surf.get_rect(center=(cfg.SCREEN_W // 2, cfg.SCREEN_H - 40))
            self.screen.blit(toast_surf, rect)


def play_level(screen: pygame.Surface, clock: pygame.time.Clock, level_number: int) -> str:
    """Thin functional wrapper so main.py doesn't need to know about
    LevelRunner internals.
    """
    return LevelRunner(screen, clock, level_number).play()
