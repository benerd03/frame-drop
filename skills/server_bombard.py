"""서버 폭격: 쿨타임마다 화면 안의 무작위 적 위치에 예고 원을 띄우고 0.6초 뒤 착탄 (GDD v2.8).

- 위치: 카메라 화면 안의 적(중간보스 포함) 중 서로 다른 적을 곳 수만큼 무작위로 고른다. 적이 곳 수보다
  적으면 있는 만큼만, 화면에 적이 없으면 쏘지 않고 바로 다음 스텝에 다시 본다.
- 위치는 쏠 때 고정한다(적은 예고 중에 빠져나갈 수 있다). 착탄 순간 반경 안에 중심이 있는 적 모두에게 피해 1번.
- 무작위는 scene.skill_rng(스폰 난수와 따로)라 무엇을 맞히든 적 배치는 바뀌지 않는다.
- 이펙트: 곳마다 예고 원 1 + 빛줄기 1 + 파문 1 (ART.md LOAD 표).
"""
import config
from entities.effect import BombBeam, BombRipple, BombWarning
from skills.base import Skill


class ServerBombard(Skill):
    key = "server_bombard"
    name = "서버 폭격"
    level_desc = (
        "4초마다 무작위 1곳에 반경 80 폭격, 피해 30",
        "2곳",
        "반경 110",
        "쿨타임 3초",
        "3곳, 피해 45",
    )

    def __init__(self, level=1):
        super().__init__(level)
        self.pending = []  # [남은 시간, x, y, 반경, 피해]

    @property
    def stats(self):
        """(곳 수, 반경, 피해, 쿨타임)"""
        return config.BOMBARD_LEVELS[self.level]

    def update(self, dt, scene):
        self._land(dt, scene)
        if not self.tick_ready(dt):
            return
        spots, radius, damage, cooldown = self.stats
        targets = self._on_screen_targets(scene)
        if not targets:
            return
        p = scene.player
        for x, y in scene.skill_rng.sample(targets, min(spots, len(targets))):
            self.pending.append([config.BOMBARD_WARN_TIME, x, y, radius, damage * p.damage_mult])
            scene.effects.spawn(BombWarning(x, y, radius))
        self.timer += cooldown * p.cooldown_mult

    def _land(self, dt, scene):
        left = []
        for strike in self.pending:
            strike[0] -= dt
            if strike[0] > 1e-9:
                left.append(strike)
                continue
            _, x, y, radius, damage = strike
            scene.engine.damage_in_radius(scene.enemies, x, y, radius, damage)
            boss = scene.boss
            if boss is not None and (boss.x - x) ** 2 + (boss.y - y) ** 2 <= radius * radius:
                boss.take_damage(damage)
            scene.effects.spawn(BombBeam(x, y))
            scene.effects.spawn(BombRipple(x, y, radius))
        self.pending = left

    @staticmethod
    def _on_screen_targets(scene):
        """카메라 화면 안 적(중간보스 포함) 위치 목록. 순서는 풀 순서 그대로(결정성)."""
        cam = scene.camera
        hw, hh = config.SCREEN_W / 2, config.SCREEN_H / 2
        e = scene.enemies
        out = [(x, y) for x, y, h in zip(e.x, e.y, e.hp)
               if h > 0 and abs(x - cam.x) <= hw and abs(y - cam.y) <= hh]
        boss = scene.boss
        if boss is not None and abs(boss.x - cam.x) <= hw and abs(boss.y - cam.y) <= hh:
            out.append((boss.x, boss.y))
        return out
