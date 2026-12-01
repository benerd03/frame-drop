"""중간보스: 개발자 (GDD "LOAD와 보스").

수가 적으므로 EnemyPool 밖의 개별 객체로 두고, 자기 위치·HP를 직접 가진다. Enemy 상속은 유지.
M3 패턴: 핫픽스 투척(부채꼴 3발, 3초), 커피 탄막(원형, 5초). 롤백은 M5.
"""
import math

import config
from entities.enemies import Enemy
from entities.projectile import BOSS_BULLET

TAU = 2 * math.pi


class DeveloperBoss(Enemy):
    radius = config.BOSS_RADIUS
    speed = config.BOSS_SPEED
    contact_damage = config.BOSS_CONTACT_DAMAGE
    color = config.COLOR_BOSS_BORDER
    uid = -2  # 관통탄의 last_hit 비교용. 풀의 uid(0 이상)와 겹치지 않는다

    def __init__(self, order, x, y):
        self.order = order  # 등장 차수 k (1부터)
        self.x = x
        self.y = y
        self.max_hp = config.BOSS_HP_PER_ORDER * order
        self.hp = self.max_hp
        mult = 1.0 + config.BOSS_SCALE_PER_ORDER * (order - 1)
        self.contact_damage = config.BOSS_CONTACT_DAMAGE * mult
        self.bullet_damage = config.BOSS_BULLET_DAMAGE * mult
        self.bullet_speed = config.BOSS_BULLET_SPEED * mult
        self.coffee_count = min(config.COFFEE_BASE + config.COFFEE_STEP * (order - 1), config.COFFEE_MAX)
        self.hotfix_timer = config.HOTFIX_PERIOD
        self.coffee_timer = config.COFFEE_PERIOD
        self.age = 0.0  # 그림 흔들림용

    @property
    def alive(self):
        return self.hp > 0

    def take_damage(self, amount):
        self.hp -= amount

    def update(self, dt, scene):
        """플레이어 추적(해킹 범위 안이면 감속 절반)과 패턴 발사."""
        self.age += dt
        p = scene.player
        dx = p.x - self.x
        dy = p.y - self.y
        d = math.hypot(dx, dy)
        if d > 1e-6:
            speed = self.speed
            hack_radius, hack_slow = scene.hack_zone
            if d <= hack_radius:
                speed *= 1.0 - hack_slow * config.BOSS_HACK_SLOW_FACTOR
            step = min(speed * dt, d)
            self.x += dx / d * step
            self.y += dy / d * step

        self.hotfix_timer -= dt
        if self.hotfix_timer <= 1e-9:
            self.hotfix_timer += config.HOTFIX_PERIOD
            self.fire_hotfix(scene.boss_bullets, p.x, p.y)
        self.coffee_timer -= dt
        if self.coffee_timer <= 1e-9:
            self.coffee_timer += config.COFFEE_PERIOD
            self.fire_coffee(scene.boss_bullets)

    def _fire(self, pool, angle):
        """상한(60발)을 넘으면 만들지 않는다. 만들었으면 True."""
        if pool.count >= config.BOSS_BULLET_CAP:
            return False
        s = self.bullet_speed
        pool.spawn(BOSS_BULLET, self.x, self.y, math.cos(angle) * s, math.sin(angle) * s,
                   self.bullet_damage, 1)
        return True

    def fire_hotfix(self, pool, tx, ty):
        """플레이어를 향해 15° 간격 부채꼴 3발."""
        aim = math.atan2(ty - self.y, tx - self.x)
        spread = math.radians(config.HOTFIX_SPREAD_DEG)
        half = (config.HOTFIX_COUNT - 1) / 2
        for k in range(config.HOTFIX_COUNT):
            self._fire(pool, aim + (k - half) * spread)

    def fire_coffee(self, pool):
        """0°부터 균등 간격 원형 탄막."""
        n = self.coffee_count
        for k in range(n):
            self._fire(pool, TAU * k / n)
