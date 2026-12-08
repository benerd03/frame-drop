"""HUD: 상단 경험치 바와 레벨, HP 바, 보유 스킬·패시브(글자), 경과 시간, LOAD 게이지."""
import math

import pygame

import config
from ui.screens import font, kfont

XP_BAR_H = 14
HP_BAR_POS = (16, 28)
HP_BAR_SIZE = (240, 16)
LIST_TOP = 54
LOAD_BAR_SIZE = (220, 16)
LOAD_BAR_TOP = 28


def format_time(seconds):
    s = int(seconds)
    return f"{s // 60:02d}:{s % 60:02d}"


def draw_hud(screen, scene):
    _draw_xp_bar(screen, scene.exp)
    _draw_hp_bar(screen, scene.player)
    _draw_owned(screen, scene)
    _draw_time(screen, scene.elapsed)
    _draw_load(screen, scene.load, scene.developer.cooldown)
    if scene.boss is not None:
        _draw_boss_bar(screen, scene.boss)
    if scene.developer.warn_timer > 0:
        _draw_force_warning(screen, scene.developer.warn_timer)
    _draw_consumable(screen, scene.consumable)


def draw_bench_hud(screen, scene, status):
    """벤치마크 HUD: 경험치·타이머 대신 단계 진행 글자를 가운데 위에."""
    _draw_hp_bar(screen, scene.player)
    _draw_owned(screen, scene)
    _draw_load(screen, scene.load)
    surf = font(32).render(status, True, config.COLOR_TEXT)
    screen.blit(surf, surf.get_rect(midtop=(screen.get_width() // 2, 24)))


def _draw_xp_bar(screen, exp):
    w = screen.get_width()
    pygame.draw.rect(screen, config.COLOR_XP_BAR_BG, (0, 0, w, XP_BAR_H))
    fill = int(w * exp.xp / exp.needed)
    if fill > 0:
        pygame.draw.rect(screen, config.COLOR_XP_BAR, (0, 0, fill, XP_BAR_H))
    text = f"Lv {exp.level}   {exp.xp} / {exp.needed}"
    # 밝은 바(#BFF8FF) 위는 어두운 글자, 빈 부분은 밝은 글자로 나눠 그린다
    old_clip = screen.get_clip()
    screen.set_clip(pygame.Rect(fill, 0, w - fill, XP_BAR_H).clip(old_clip))
    screen.blit(font(18).render(text, True, config.COLOR_TEXT), (8, 1))
    if fill > 0:
        screen.set_clip(pygame.Rect(0, 0, fill, XP_BAR_H).clip(old_clip))
        screen.blit(font(18).render(text, True, config.COLOR_XP_TEXT_ON_BAR), (8, 1))
    screen.set_clip(old_clip)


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


def _draw_load(screen, load, cooldown=0.0):
    """오른쪽 위: LOAD 게이지(상태 색)와 개발자 상태 글자. 재정비 중이면 상태 왼쪽에 "재정비 중 N초"."""
    w, h = LOAD_BAR_SIZE
    x = screen.get_width() - w - 16
    y = LOAD_BAR_TOP
    label, color = load.state
    pygame.draw.rect(screen, config.COLOR_LOAD_BAR_BG, (x, y, w, h))
    fill = int(w * load.display_value / 100.0)
    if fill > 0:
        pygame.draw.rect(screen, color, (x, y, fill, h))
    pygame.draw.rect(screen, config.COLOR_TEXT, (x, y, w, h), 1)
    text = font(22).render(f"LOAD {load.display_value:3.0f}%", True, config.COLOR_TEXT)
    screen.blit(text, text.get_rect(topright=(x - 8, y)))
    state = kfont(17, bold=True).render(f"개발자: {label}", True, color)
    rect = state.get_rect(topright=(x + w, y + h + 4))
    screen.blit(state, rect)
    if cooldown > 0:
        rest = kfont(17, bold=True).render(
            f"{config.BOSS_COOLDOWN_TEXT} {math.ceil(cooldown - 1e-9)}초 ·", True, config.COLOR_TEXT_DIM)
        screen.blit(rest, rest.get_rect(topright=(rect.left - 6, rect.top)))


def _draw_force_warning(screen, remaining):
    """중간보스 강제 등장 전 경고(GDD v2.10): 화면 위쪽 빨강 띠와 문구. 0.25초마다 밝기가 바뀐다."""
    w = screen.get_width()
    y, h = 118, 44
    band = pygame.Surface((w, h), pygame.SRCALPHA)
    strong = int(remaining / 0.25) % 2 == 0
    band.fill((*config.COLOR_BOSS_BORDER, 170 if strong else 110))
    screen.blit(band, (0, y))
    text = kfont(24, bold=True).render(
        f"{config.BOSS_FORCE_WARN_TEXT}  {max(1, math.ceil(remaining - 1e-9))}", True, config.COLOR_TEXT)
    screen.blit(text, text.get_rect(center=(w // 2, y + h // 2)))


def _draw_boss_bar(screen, boss):
    """가운데 위(경과 시간 아래): 중간보스 HP 바."""
    w, h = 420, 14
    x = (screen.get_width() - w) // 2
    y = 92
    pygame.draw.rect(screen, config.COLOR_HP_BAR_BG, (x, y, w, h))
    fill = int(w * max(boss.hp, 0) / boss.max_hp)
    if fill > 0:
        pygame.draw.rect(screen, config.COLOR_BOSS_BORDER, (x, y, fill, h))
    pygame.draw.rect(screen, config.COLOR_TEXT, (x, y, w, h), 1)
    label = kfont(16, bold=True).render(f"개발자 ({boss.order}차)  {max(0, int(boss.hp))} / {boss.max_hp}",
                                        True, config.COLOR_TEXT)
    screen.blit(label, label.get_rect(midbottom=(screen.get_width() // 2, y - 2)))


def _draw_consumable(screen, item):
    """아래 가운데: 보관 중인 일회용과 "SPACE". 비어 있으면 흐리게 빈 칸."""
    w, h = 220, 40
    x = (screen.get_width() - w) // 2
    y = screen.get_height() - h - 14
    back = pygame.Surface((w, h), pygame.SRCALPHA)
    back.fill((0, 0, 0, 150))
    screen.blit(back, (x, y))
    border = config.COLOR_CONSUMABLE_TEXT if item else config.COLOR_TEXT_DIM
    pygame.draw.rect(screen, border, (x, y, w, h), 1)
    key = font(22).render("SPACE", True, config.COLOR_TEXT_DIM)
    screen.blit(key, key.get_rect(midleft=(x + 12, y + h // 2)))
    text = item.name if item else "-"
    color = config.COLOR_CONSUMABLE_TEXT if item else config.COLOR_TEXT_DIM
    name = kfont(20, bold=True).render(text, True, color)
    screen.blit(name, name.get_rect(midright=(x + w - 14, y + h // 2)))
