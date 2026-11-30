"""게임 위에 겹치는 화면: PAUSED 오버레이, GAME OVER."""
import pygame

import config

_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def _dim(screen, alpha=150):
    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, alpha))
    screen.blit(shade, (0, 0))


def draw_centered(screen, text, size, y, color=config.COLOR_TEXT):
    surf = font(size).render(text, True, color)
    screen.blit(surf, surf.get_rect(center=(screen.get_width() // 2, y)))


def draw_paused(screen):
    _dim(screen)
    h = screen.get_height()
    draw_centered(screen, "PAUSED", 96, h // 2 - 20)
    draw_centered(screen, "ESC to resume", 32, h // 2 + 40)
