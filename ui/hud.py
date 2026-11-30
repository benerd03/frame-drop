"""HUD. M1에서는 HP 바와 경과 시간만 그린다.

상단 가로줄은 M2의 경험치 바 자리로 비워 두고, HP 바는 그 아래에 둔다.
"""
import pygame

import config
from ui.screens import font

HP_BAR_POS = (16, 28)
HP_BAR_SIZE = (240, 16)


def format_time(seconds):
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def draw_hud(screen, scene):
    _draw_hp_bar(screen, scene.player)
    _draw_time(screen, scene.elapsed)


def _draw_time(screen, elapsed):
    surf = font(40).render(format_time(elapsed), True, config.COLOR_TEXT)
    screen.blit(surf, surf.get_rect(midtop=(screen.get_width() // 2, 24)))


def _draw_hp_bar(screen, player):
    x, y = HP_BAR_POS
    w, h = HP_BAR_SIZE
    pygame.draw.rect(screen, config.COLOR_HP_BAR_BG, (x, y, w, h))
    fill = int(w * player.hp / player.max_hp)
    if fill > 0:
        pygame.draw.rect(screen, config.COLOR_HP_BAR, (x, y, fill, h))
    pygame.draw.rect(screen, config.COLOR_TEXT, (x, y, w, h), 1)
    label = font(22).render(f"{player.hp} / {player.max_hp}", True, config.COLOR_TEXT)
    screen.blit(label, (x + w + 8, y))
