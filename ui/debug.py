"""F3 디버그 표시: FPS, 프레임 시간(ms), 오브젝트 수, 버전 이름."""
from collections import deque

import pygame

import config
from ui.screens import font


class FrameStats:
    """최근 프레임 시간(초)의 이동 평균."""

    def __init__(self, n=config.DEBUG_AVG_FRAMES):
        self.times = deque(maxlen=n)

    def add(self, seconds):
        if seconds > 0:
            self.times.append(seconds)

    @property
    def frame_ms(self):
        return 1000.0 * sum(self.times) / len(self.times) if self.times else 0.0

    @property
    def fps(self):
        ms = self.frame_ms
        return 1000.0 / ms if ms > 0 else 0.0


def draw_debug(screen, stats, objects, version, extra=()):
    """오른쪽 아래에 디버그 정보를 그린다. extra는 덧붙일 줄들."""
    lines = [f"{version}",
             f"FPS {stats.fps:6.1f}",
             f"frame {stats.frame_ms:7.2f} ms",
             f"objects {objects}"]
    lines += list(extra)
    f = font(22)
    w, h = screen.get_size()
    line_h = 20
    box_w = 200
    box_h = line_h * len(lines) + 10
    back = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    back.fill((0, 0, 0, 170))
    x = w - box_w - 10
    y = h - box_h - 10
    screen.blit(back, (x, y))
    for i, line in enumerate(lines):
        screen.blit(f.render(line, True, config.COLOR_TEXT), (x + 8, y + 6 + i * line_h))
