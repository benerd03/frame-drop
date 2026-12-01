"""공격 드론: 플레이어 주위 반경 60 px 궤도를 초당 1바퀴 돌며, 드론마다 가까운 적을 쏜다."""
import math

import config
from entities.projectile import DRONE, DroneBullet
from skills.base import Skill, fire_at_nearest

TAU = 2 * math.pi


class Drone(Skill):
    key = "drone"
    name = "공격 드론"
    level_desc = (
        "드론 1대가 주위를 돌며 0.8초마다 사격, 피해 8",
        "드론 2대",
        "사격 간격 0.5초",
        "드론 3대",
        "피해 14",
    )
    range = config.PACKET_RANGE  # 탄속 × 수명 = 750 px

    def __init__(self, level=1):
        super().__init__(level)
        self.angle = 0.0

    @property
    def stats(self):
        """(드론 수, 사격 간격, 피해)"""
        return config.DRONE_LEVELS[self.level]

    def positions(self, px, py):
        n = self.stats[0]
        r = config.DRONE_ORBIT_RADIUS
        return [(px + r * math.cos(self.angle + TAU * k / n),
                 py + r * math.sin(self.angle + TAU * k / n)) for k in range(n)]

    def update(self, dt, scene):
        self.angle = (self.angle + TAU * config.DRONE_ORBIT_SPEED * dt) % TAU
        if not self.tick_ready(dt):
            return
        _, interval, damage = self.stats
        player = scene.player
        fired = 0
        for x, y in self.positions(player.x, player.y):
            fired += fire_at_nearest(scene, x, y, 1, self.range, DRONE, DroneBullet.speed,
                                     damage * player.damage_mult, 1)
        if fired:
            self.timer += interval * player.cooldown_mult

    def load_count(self):
        return self.stats[0]  # 드론은 상시 1대씩 센다

    def shapes(self, scene):
        p = scene.player
        return [(x, y, config.DRONE_RADIUS, config.COLOR_DRONE, 0)
                for x, y in self.positions(p.x, p.y)]
