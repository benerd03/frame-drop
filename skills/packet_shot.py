"""패킷 샷 Lv1: 1초마다 사거리 750 px 안의 가장 가까운 적에게 1발, 피해 10."""
import math

import config
from entities.projectile import PACKET, PacketBullet
from skills.base import Skill


class PacketShot(Skill):
    key = "packet_shot"
    name = "패킷 샷"
    level_desc = (
        "1초마다 가장 가까운 적에게 1발, 피해 10",
        "2발",
        "피해 15",
        "관통 1회",
        "3발, 쿨타임 0.7초",
    )

    cooldown = config.PACKET_COOLDOWN
    damage = config.PACKET_DAMAGE
    pierce = 1          # 명중 가능한 적 수 (Lv4 관통은 M2)
    range = config.PACKET_RANGE

    def update(self, dt, scene):
        self.timer -= dt
        if self.timer > 0:
            return
        player = scene.player
        target = scene.enemies.find_nearest(player.x, player.y, self.range)
        if target < 0:
            self.timer = 0.0  # 사거리 안에 적이 없으면 쏘지 않고, 들어오는 즉시 쏜다
            return
        dx = scene.enemies.x[target] - player.x
        dy = scene.enemies.y[target] - player.y
        d = math.hypot(dx, dy)
        if d > 1e-6:
            dx /= d
            dy /= d
        else:
            dx, dy = 1.0, 0.0
        speed = PacketBullet.speed
        scene.projectiles.spawn(PACKET, player.x, player.y, dx * speed, dy * speed,
                                self.damage, self.pierce)
        self.timer += self.cooldown
