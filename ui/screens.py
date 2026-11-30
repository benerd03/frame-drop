"""게임 위에 겹치는 화면: PAUSED 오버레이, GAME OVER."""
import pygame

import config

_fonts = {}
_kfonts = {}


def font(size):
    """영문·숫자용 기본 글꼴."""
    if size not in _fonts:
        _fonts[size] = pygame.font.Font(None, size)
    return _fonts[size]


def kfont(size, bold=False):
    """한글용 글꼴: Windows 맑은 고딕. 없으면 pygame이 기본 글꼴로 대체한다."""
    key = (size, bold)
    if key not in _kfonts:
        _kfonts[key] = pygame.font.SysFont("malgungothic", size, bold=bold)
    return _kfonts[key]


def dim(screen, alpha=150):
    shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    shade.fill((0, 0, 0, alpha))
    screen.blit(shade, (0, 0))


def draw_centered(screen, text, size, y, color=config.COLOR_TEXT):
    surf = font(size).render(text, True, color)
    screen.blit(surf, surf.get_rect(center=(screen.get_width() // 2, y)))


def draw_paused(screen):
    dim(screen)
    h = screen.get_height()
    draw_centered(screen, "PAUSED", 96, h // 2 - 20)
    draw_centered(screen, "ESC to resume", 32, h // 2 + 40)


def draw_game_over(screen, lines):
    """lines: 제목 아래에 보여 줄 결과 줄들."""
    dim(screen, 170)
    h = screen.get_height()
    draw_centered(screen, "GAME OVER", 110, h // 2 - 70, config.COLOR_HP_BAR)
    y = h // 2
    for line in lines:
        draw_centered(screen, line, 36, y)
        y += 38
    draw_centered(screen, "R to restart", 32, y + 24)
