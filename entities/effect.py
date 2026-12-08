"""이펙트: 수명이 있는 짧은 연출 (docs/ART.md "구현 메모").

이펙트 1개 = LOAD 1. 수명 0.1~0.6초, 사라질 때 알파를 0까지 낮춘다.
벤치마크에서도 일반 플레이와 똑같이 만들고 그린다. 버전 교체 대상이 아니라 모든 버전이 같은 코드를 쓴다.
"""
import math
import random

import pygame

import config


class Effect:
    lifetime = 0.2

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.age = 0.0

    @property
    def progress(self):
        """0(막 생김) → 1(끝)."""
        return min(self.age / self.lifetime, 1.0)

    def update(self, dt):
        """수명이 남았으면 True."""
        self.age += dt
        return self.age < self.lifetime - 1e-9

    def draw(self, screen, ox, oy):
        raise NotImplementedError


class HitFlash(Effect):
    """패킷 샷·드론 탄 명중: 짧은 선 6개가 바깥으로 퍼지는 섬광 0.2초."""

    lifetime = config.HIT_FLASH_TIME
    SIZE = 40  # 그릴 Surface 한 변(px)
    _dirs = [(math.cos(math.tau * k / 6), math.sin(math.tau * k / 6)) for k in range(6)]

    def draw(self, screen, ox, oy):
        t = self.progress
        alpha = int(255 * (1.0 - t))
        surf = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)
        c = self.SIZE / 2
        inner = 3 + 9 * t
        outer = inner + 6 * (1.0 - t) + 2
        color = (*config.COLOR_FLASH, alpha)
        for dx, dy in self._dirs:
            pygame.draw.line(surf, color, (c + dx * inner, c + dy * inner),
                             (c + dx * outer, c + dy * outer), 2)
        screen.blit(surf, (self.x + ox - c, self.y + oy - c))


class FirewallRipple(Effect):
    """방화벽이 피해를 막는 순간 바깥으로 퍼지는 파문 0.3초."""

    lifetime = config.FIREWALL_RIPPLE_TIME
    R0 = config.PLAYER_RADIUS + 5
    R1 = config.FIREWALL_RIPPLE_RADIUS

    def draw(self, screen, ox, oy):
        t = self.progress
        r = self.R0 + (self.R1 - self.R0) * t
        size = int(self.R1 * 2 + 8)
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size / 2
        pygame.draw.circle(surf, (*config.COLOR_SHIELD, int(230 * (1.0 - t))), (c, c), r, 3)
        screen.blit(surf, (self.x + ox - c, self.y + oy - c))


COLOR_ALLY = (91, 215, 227)   # #5BD7E3 아군 스킬
WHITE = (255, 255, 255)


class Zap(Effect):
    """과전류: 대상들을 잇는 노랑-흰 지그재그 선, 굵기 3겹으로 빛 번짐, 0.15초 깜빡이며 사라짐."""

    lifetime = config.ZAP_TIME

    def __init__(self, points):
        super().__init__(*points[0])
        # 지그재그 꺾임은 만들 때 한 번 정한다(그림 전용 난수, 시뮬레이션 난수와 무관)
        rng = random.Random(int(sum(x * 7 + y * 13 for x, y in points)) & 0xFFFFFFFF)
        path = [points[0]]
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            dx, dy = x1 - x0, y1 - y0
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d, dx / d
            n = max(2, int(d // 18))
            for k in range(1, n):
                t = k / n
                off = rng.uniform(-7, 7)
                path.append((x0 + dx * t + nx * off, y0 + dy * t + ny * off))
            path.append((x1, y1))
        self.path = path

    def draw(self, screen, ox, oy):
        if int(self.age / 0.03) % 2 == 1:  # 깜빡임
            return
        fade = 1.0 - self.progress
        xs = [x for x, _ in self.path]
        ys = [y for _, y in self.path]
        pad = 8
        left, top = min(xs) - pad, min(ys) - pad
        w, h = int(max(xs) - left + pad) + 1, int(max(ys) - top + pad) + 1
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        pts = [(x - left, y - top) for x, y in self.path]
        for width, color, a in ((7, config.COLOR_FLASH, 70), (4, config.COLOR_FLASH, 160), (1, WHITE, 255)):
            pygame.draw.lines(surf, (*color, int(a * fade)), False, pts, width)
        screen.blit(surf, (left + ox, top + oy))


class BombWarning(Effect):
    """서버 폭격 예고: 청록 점선 원 0.6초(바닥에 놓인 범위 원)."""

    lifetime = config.BOMBARD_WARN_TIME
    DASHES = 16

    def __init__(self, x, y, radius):
        super().__init__(x, y)
        self.radius = radius

    def draw(self, screen, ox, oy):
        r = self.radius
        size = int(r * 2 + 6)
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size / 2
        rect = pygame.Rect(c - r, c - r, r * 2, r * 2)
        spin = self.age * 2.0
        step = math.tau / self.DASHES
        a = int(180 + 75 * self.progress)  # 착탄이 가까울수록 진해짐
        # SRCALPHA 면 안에서는 섞이지 않고 덮어쓰므로 채움을 먼저, 점선을 나중에 그린다
        pygame.draw.circle(surf, (*COLOR_ALLY, 30), (c, c), r)
        for k in range(self.DASHES):
            s = spin + k * step
            pygame.draw.arc(surf, (*COLOR_ALLY, a), rect, s, s + step * 0.5, 3)
        screen.blit(surf, (self.x + ox - c, self.y + oy - c))


class BombBeam(Effect):
    """서버 폭격 착탄: 위에서 떨어지는 빛줄기 0.15초."""

    lifetime = config.BOMBARD_BEAM_TIME
    HEIGHT = 420

    def draw(self, screen, ox, oy):
        fade = 1.0 - self.progress
        w = 22
        surf = pygame.Surface((w, self.HEIGHT), pygame.SRCALPHA)
        for width, color, a in ((22, COLOR_ALLY, 70), (12, COLOR_ALLY, 150), (4, WHITE, 255)):
            x0 = (w - width) / 2
            pygame.draw.rect(surf, (*color, int(a * fade)), (x0, 0, width, self.HEIGHT))
        screen.blit(surf, (self.x + ox - w / 2, self.y + oy - self.HEIGHT))


class BombRipple(Effect):
    """서버 폭격 착탄 뒤 퍼지는 파문과 입자 6개 0.3초."""

    lifetime = config.BOMBARD_RIPPLE_TIME
    _dirs = [(math.cos(math.tau * k / 6 + 0.3), math.sin(math.tau * k / 6 + 0.3)) for k in range(6)]

    def __init__(self, x, y, radius):
        super().__init__(x, y)
        self.radius = radius

    def draw(self, screen, ox, oy):
        t = self.progress
        fade = 1.0 - t
        R = self.radius
        size = int(R * 2 + 24)
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size / 2
        pygame.draw.circle(surf, (*COLOR_ALLY, int(220 * fade)), (c, c), max(2, R * (0.3 + 0.7 * t)), 3)
        for dx, dy in self._dirs:
            d = R * (0.2 + 0.9 * t)
            pygame.draw.circle(surf, (*WHITE, int(255 * fade)), (c + dx * d, c + dy * d), 3)
        screen.blit(surf, (self.x + ox - c, self.y + oy - c))


class EffectPool:
    """살아 있는 이펙트 목록. 스텝마다 수명을 줄이고 끝난 것을 지운다."""

    def __init__(self):
        self.items = []

    @property
    def count(self):
        return len(self.items)

    def spawn(self, effect):
        self.items.append(effect)

    def update(self, dt):
        self.items = [e for e in self.items if e.update(dt)]

    def clear(self):
        self.items.clear()

    def draw(self, screen, ox, oy):
        for e in self.items:
            e.draw(screen, ox, oy)
