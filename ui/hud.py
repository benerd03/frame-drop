"""HUD: 상단 경험치 바와 레벨, HP 바, 보유 스킬·패시브(글자), 경과 시간."""
import pygame

import config
from ui.screens import font, kfont

XP_BAR_H = 14
HP_BAR_POS = (16, 28)
HP_BAR_SIZE = (240, 16)
LIST_TOP = 54


def format_time(seconds):
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def draw_hud(screen, scene):
    _draw_xp_bar(screen, scene.exp)
    _draw_hp_bar(screen, scene.player)
    _draw_owned(screen, scene)
    _draw_time(screen, scene.elapsed)


def draw_bench_hud(screen, scene, status):
    """벤치마크 HUD: 경험치·타이머 대신 단계 진행 글자를 가운데 위에."""
    _draw_hp_bar(screen, scene.player)
    _draw_owned(screen, scene)
    surf = font(32).render(status, True, config.COLOR_TEXT)
    screen.blit(surf, surf.get_rect(midtop=(screen.get_width() // 2, 24)))


def _draw_xp_bar(screen, exp):
    w = screen.get_width()
    pygame.draw.rect(screen, config.COLOR_XP_BAR_BG, (0, 0, w, XP_BAR_H))
    fill = int(w * exp.xp / exp.needed)
    if fill > 0:
        pygame.draw.rect(screen, config.COLOR_XP_BAR, (0, 0, fill, XP_BAR_H))
    label = font(18).render(f"Lv {exp.level}   {exp.xp} / {exp.needed}", True, config.COLOR_TEXT)
    screen.blit(label, (8, 1))


def _draw_hp_bar(screen, player):
    x, y = HP_BAR_POS
    w, h = HP_BAR_SIZE
    pygame.draw.rect(screen, config.COLOR_HP_BAR_BG, (x, y, w, h))
    fill = int(w * player.hp / player.max_hp)
    if fill > 0:
        pygame.draw.rect(screen, config.COLOR_HP_BAR, (x, y, fill, h))
    pygame.draw.rect(screen, config.COLOR_TEXT, (x, y, w, h), 1)
    label = font(22).render(f"{int(player.hp)} / {player.max_hp}", True, config.COLOR_TEXT)
    screen.blit(label, (x + w + 8, y))


def _draw_owned(screen, scene):
    """보유 스킬(초록)과 패시브(파랑)를 "이름 Lv3"으로. 아이콘은 M6."""
    f = kfont(17)
    x, y = HP_BAR_POS[0], LIST_TOP
    rows = len(scene.skills) + len(scene.passives)
    if rows:  # 적이 아래에 깔려도 읽히도록 반투명 바탕
        back = pygame.Surface((170, rows * 22 + 6), pygame.SRCALPHA)
        back.fill((0, 0, 0, 140))
        screen.blit(back, (x - 6, y - 3))
    for skill in scene.skills:
        screen.blit(f.render(f"{skill.name} Lv{skill.level}", True, config.COLOR_SKILL_TEXT), (x, y))
        y += 22
    for p in scene.passives:
        screen.blit(f.render(f"{p.name} Lv{p.level}", True, config.COLOR_PASSIVE_TEXT), (x, y))
        y += 22


def _draw_time(screen, elapsed):
    surf = font(40).render(format_time(elapsed), True, config.COLOR_TEXT)
    screen.blit(surf, surf.get_rect(midtop=(screen.get_width() // 2, 24)))
