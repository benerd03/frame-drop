"""이펙트: 수명이 있는 짧은 연출 (docs/ART.md "구현 메모").

이펙트 1개 = LOAD 1. 수명 0.1~0.6초, 사라질 때 알파를 0까지 낮춘다.
벤치마크에서도 일반 플레이와 똑같이 만들고 그린다. 버전 교체 대상이 아니라 모든 버전이 같은 코드를 쓴다.
"""
import math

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
