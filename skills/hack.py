"""해킹: 플레이어를 중심으로 항상 켜진 감속 범위. Lv4부터 0.5초마다 범위 안 적에게 피해.

보스에게는 감속이 절반만 걸리고(entities/boss.py), 피해는 그대로 준다.
"""
import config
from skills.base import Skill


class Hack(Skill):
    key = "hack"
    name = "해킹"
    level_desc = (
        "반경 120 안의 적 30% 감속",
        "반경 150",
        "감속 45%",
        "범위 안 초당 피해 5",
        "반경 200, 감속 60%",
    )

    @property
    def stats(self):
        """(반경, 감속률, 초당 피해)"""
        return config.HACK_LEVELS[self.level]

    def update(self, dt, scene):
        radius, slow, dps = self.stats
        scene.hack_zone = (radius, slow)
        if dps <= 0:
            return
        # 피해 간격은 쿨타임이 아니라 고정 0.5초(오버클럭 미적용)
        if not self.tick_ready(dt):
            return
        p = scene.player
        damage = dps * config.HACK_TICK * p.damage_mult
        scene.engine.damage_in_radius(scene.enemies, p.x, p.y, radius, damage)
        boss = scene.boss
        if boss is not None and (boss.x - p.x) ** 2 + (boss.y - p.y) ** 2 <= radius * radius:
            boss.take_damage(damage)
        self.timer += config.HACK_TICK

    def shapes(self, scene):
        p = scene.player
        return [(p.x, p.y, self.stats[0], config.COLOR_HACK, 2)]
