import math

import config
from entities.base import GameObject


class Player(GameObject):
    radius = config.PLAYER_RADIUS
    color = config.COLOR_PLAYER

    def __init__(self, x=0.0, y=0.0):
        self.x = x
        self.y = y
        self.max_hp = config.PLAYER_MAX_HP
        self.hp = self.max_hp
        self.speed = config.PLAYER_SPEED
        self.absorb_radius = config.PLAYER_ABSORB_RADIUS
        self.invuln = 0.0  # 남은 무적 시간(초)

    @property
    def alive(self):
        return self.hp > 0

    def move(self, dx, dy, dt):
        """dx, dy는 -1/0/1 입력 방향. 대각선은 정규화한다."""
        if dx == 0 and dy == 0:
            return
        length = math.hypot(dx, dy)
        self.x += dx / length * self.speed * dt
        self.y += dy / length * self.speed * dt

    def update_timers(self, dt):
        if self.invuln > 0:
            self.invuln -= dt
            if self.invuln < 1e-9:  # 0.5 - 30 × (1/60)의 부동소수점 오차로 1스텝 더 끌지 않게
                self.invuln = 0.0

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    def take_damage(self, amount):
        """무적 중이면 무시. 피해를 받았으면 True."""
        if amount <= 0 or self.invuln > 0 or not self.alive:
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln = config.PLAYER_INVULN_TIME
        return True
