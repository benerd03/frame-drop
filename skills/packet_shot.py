"""패킷 샷: 쿨타임마다 사거리 750 px 안의 가까운 적들에게 1발씩."""
import config
from entities.projectile import PACKET, PacketBullet
from skills.base import Skill, fire_at_nearest


class PacketShot(Skill):
    key = "packet_shot"
    name = "패킷 샷"
    level_desc = (
        "0.5초마다 가장 가까운 적에게 1발, 피해 10",
        "2발",
        "피해 15, 쿨타임 0.6초",
        "관통 1회",
        "3발, 쿨타임 0.7초",
    )
    range = config.PACKET_RANGE

    @property
    def stats(self):
        """(발 수, 피해, pierce, 쿨타임)"""
        return config.PACKET_LEVELS[self.level]

    def update(self, dt, scene):
        if not self.tick_ready(dt):
            return
        shots, damage, pierce, cooldown = self.stats
        player = scene.player
        fired = fire_at_nearest(scene, player.x, player.y, shots, self.range,
                                PACKET, PacketBullet.speed, damage * player.damage_mult, pierce)
        if fired:  # 사거리 안에 적이 없으면 쏘지 않고, 들어오는 즉시 쏜다
            self.timer += cooldown * player.cooldown_mult
