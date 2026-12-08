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
        "드론 1대가 주위를 돌며 0.4초마다 사격, 피해 8",
        "드론 2대, 사격 간격 0.45초",
        "피해 11",
        "드론 3대, 사격 간격 0.5초",
        "피해 14",
    )
    range = config.PACKET_RANGE  # 탄속 × 수명 = 750 px

    def __init__(self, level=1):
        super().__init__(level)
        self.angle = 0.0
        # 드론마다 마지막 발사 (게임 시각, 방향(라디안), 명중 위치 x, y). 그림 전용이며
        # EffectPool·LOAD·total_objects에는 넣지 않는다. 명중 위치 = 노린 적의 발사 순간 위치
        # (드론 탄은 대개 생성된 스텝에 바로 맞는다).
        self.last_shots = []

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
        n, interval, damage = self.stats
        player = scene.player
        shots = self.last_shots
        if len(shots) != n:
            shots[:] = (shots + [None] * n)[:n]
        fired = 0
        for k, (x, y) in enumerate(self.positions(player.x, player.y)):
            targets = fire_at_nearest(scene, x, y, 1, self.range, DRONE, DroneBullet.speed,
                                      damage * player.damage_mult, 1)
            if targets:
                fired += 1
                tx, ty = targets[0]
                shots[k] = (scene.elapsed, math.atan2(ty - y, tx - x), tx, ty)
        if fired:
            self.timer += interval * player.cooldown_mult

    def load_count(self):
        return self.stats[0]  # 드론은 상시 1대씩 센다

    def facing(self, k):
        """k번 드론이 향하는 방향: 마지막으로 쏜 적 방향, 아직 안 쐈으면 궤도 진행 방향."""
        shot = self.last_shots[k] if k < len(self.last_shots) else None
        if shot is not None:
            return shot[1]
        return self.angle + TAU * k / self.stats[0] + math.pi / 2

    def shapes(self, scene):
        p = scene.player
        return [(x, y, config.DRONE_RADIUS, config.COLOR_DRONE, 0)
                for x, y in self.positions(p.x, p.y)]
