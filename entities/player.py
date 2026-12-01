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
        self.cooldown_mult = 1.0  # 오버클럭
        self.damage_mult = 1.0    # 연산 강화
        self.invuln = 0.0  # 남은 무적 시간(초)
        self.invincible = False  # 벤치마크용: 모든 피해 무시

    def apply_passives(self, passives):
        """보유 패시브 레벨로 능력치를 다시 계산한다. 최대 HP가 늘면 늘어난 만큼 회복한다."""
        lv = {p.key: p.level for p in passives}
        old_max = self.max_hp
        self.max_hp = config.PLAYER_MAX_HP + config.MEMORY_HP_PER_LEVEL * lv.get("memory", 0)
        if self.max_hp > old_max:
            self.hp += self.max_hp - old_max
        self.hp = min(self.hp, self.max_hp)
        self.cooldown_mult = config.OVERCLOCK_COOLDOWN_MULT ** lv.get("overclock", 0)
        self.damage_mult = 1.0 + config.COMPUTE_DAMAGE_PER_LEVEL * lv.get("compute", 0)
        self.speed = config.PLAYER_SPEED * (1.0 + config.FASTLINE_SPEED_PER_LEVEL * lv.get("fastline", 0))
        self.absorb_radius = config.PLAYER_ABSORB_RADIUS * (
            1.0 + config.COLLECTOR_RADIUS_PER_LEVEL * lv.get("collector", 0))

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
