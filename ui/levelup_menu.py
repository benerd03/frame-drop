"""레벨업 창: 증강 카드 최대 3장. 1·2·3 키나 마우스 클릭으로 고른다."""
import pygame

import config
from ui.screens import dim, kfont

CARD_W = 320
CARD_H = 230
CARD_GAP = 30
CARD_TOP = 250

_NUM_KEYS = {
    pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2,
    pygame.K_KP1: 0, pygame.K_KP2: 1, pygame.K_KP3: 2,
}


def _wrap(text, fnt, width):
    """글자 단위로 줄바꿈(한글은 띄어쓰기가 적어도 넘치지 않게)."""
    lines, line = [], ""
    for ch in text:
        if fnt.size(line + ch)[0] > width and line:
            lines.append(line)
            line = ch.lstrip()
        else:
            line += ch
    if line:
        lines.append(line)
    return lines


class LevelUpMenu:
    def __init__(self, choices, level, remaining=0, screen_w=config.SCREEN_W):
        self.choices = choices
        self.level = level          # 지금 도달한 레벨
        self.remaining = remaining  # 이 창 뒤에 더 남은 레벨업 창 수
        n = len(choices)
        total = n * CARD_W + (n - 1) * CARD_GAP
        left = (screen_w - total) // 2
        self.rects = [pygame.Rect(left + i * (CARD_W + CARD_GAP), CARD_TOP, CARD_W, CARD_H)
                      for i in range(n)]

    def handle_event(self, event):
        """고른 선택지 인덱스, 아직 안 골랐으면 None."""
        if event.type == pygame.KEYDOWN:
            idx = _NUM_KEYS.get(event.key)
            if idx is not None and idx < len(self.choices):
                return idx
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(event.pos):
                    return i
        return None

    def draw(self, screen):
        dim(screen, 160)
        w = screen.get_width()
        title = kfont(48, bold=True).render(f"레벨 업!  Lv {self.level}", True, config.COLOR_TEXT)
        screen.blit(title, title.get_rect(center=(w // 2, 170)))
        sub = "1 · 2 · 3 키 또는 클릭으로 선택"
        if self.remaining:
            sub += f"   (남은 선택 {self.remaining}번)"
        sub_s = kfont(20).render(sub, True, config.COLOR_TEXT_DIM)
        screen.blit(sub_s, sub_s.get_rect(center=(w // 2, 215)))

        mouse = pygame.mouse.get_pos() if pygame.display.get_init() else (-1, -1)
        for i, (aug, rect) in enumerate(zip(self.choices, self.rects)):
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(screen, config.COLOR_CARD_BG, rect, border_radius=10)
            border = config.COLOR_CARD_HOVER if hover else config.COLOR_CARD_BORDER
            pygame.draw.rect(screen, border, rect, 3 if hover else 2, border_radius=10)

            x, y = rect.x + 18, rect.y + 14
            key = kfont(22, bold=True).render(f"[{i + 1}]", True, config.COLOR_CARD_HOVER)
            screen.blit(key, (x, y))
            cat = kfont(18).render(aug.category, True, config.COLOR_TEXT_DIM)
            screen.blit(cat, (x + 48, y + 3))
            y += 40
            name = kfont(28, bold=True).render(aug.title, True, config.COLOR_TEXT)
            screen.blit(name, (x, y))
            y += 48
            body = kfont(20)
            for line in _wrap(aug.description, body, CARD_W - 36):
                screen.blit(body.render(line, True, config.COLOR_TEXT), (x, y))
                y += 28
