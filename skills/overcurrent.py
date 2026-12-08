"""과전류: 쿨타임마다 전격이 적 여러 마리를 연쇄 공격 (GDD v2.8).

- 첫 대상: 플레이어에게서 300 px 안의 가장 가까운 적(중간보스 포함). 없으면 쏘지 않고 바로 다음 스텝에 다시 본다.
- 연쇄: 직전 대상에서 150 px 안의 가장 가까운, 이번 발동에서 아직 안 맞은 적. 없으면 거기서 끊긴다.
- 같은 적은 한 번 발동에 한 번만 맞는다. 피해는 발동 순간 모두 들어간다(투사체 없음).
- 이펙트: 전격 1개 + 맞은 적마다 명중 섬광 1개 (ART.md LOAD 표).
"""
import config
from entities.effect import HitFlash, Zap
from skills.base import Skill


class Overcurrent(Skill):
    key = "overcurrent"
    name = "과전류"
    level_desc = (
        "2초마다 전격이 적 3마리를 연쇄 공격, 피해 12",
        "연쇄 4",
        "피해 18",
        "쿨타임 1.4초",
        "연쇄 6",
    )

    @property
    def stats(self):
        """(연쇄 수, 피해, 쿨타임)"""
        return config.OVERCURRENT_LEVELS[self.level]

    def update(self, dt, scene):
        if not self.tick_ready(dt):
            return
        chain, damage, cooldown = self.stats
        p = scene.player
        damage *= p.damage_mult
        enemies = scene.enemies
        hit_uids = set()
        boss_hit = False
        x, y = p.x, p.y
        reach = config.OVERCURRENT_RANGE
        points = [(x, y)]
        for _ in range(chain):
            target = self._next_target(scene, x, y, reach, hit_uids, boss_hit)
            if target is None:
                break
            idx, x, y = target
            if idx is None:
                scene.boss.take_damage(damage)
                boss_hit = True
            else:
                enemies.hp[idx] -= damage
                hit_uids.add(enemies.uid[idx])
            points.append((x, y))
            scene.effects.spawn(HitFlash(x, y))
            reach = config.OVERCURRENT_CHAIN_RANGE
        if len(points) > 1:
            scene.effects.spawn(Zap(points))
            self.timer += cooldown * p.cooldown_mult

    @staticmethod
    def _next_target(scene, x, y, reach, hit_uids, boss_hit):
        """(x, y)에서 reach 안의 가장 가까운, 아직 안 맞은 대상. (적 인덱스 또는 보스면 None, x, y) / 없으면 None."""
        enemies = scene.enemies
        best = None
        k = len(hit_uids) + 1
        while True:
            idxs = enemies.find_k_nearest(x, y, k, reach)
            for i in idxs:
                if enemies.uid[i] not in hit_uids and enemies.hp[i] > 0:
                    dx, dy = enemies.x[i] - x, enemies.y[i] - y
                    best = (dx * dx + dy * dy, i, enemies.x[i], enemies.y[i])
                    break
            if best is not None or len(idxs) < k:
                break
            k *= 2  # 가까운 k마리가 모두 이미 맞은 적이면 더 넓게 본다
        boss = scene.boss
        if boss is not None and not boss_hit:
            d2 = (boss.x - x) ** 2 + (boss.y - y) ** 2
            if d2 <= reach * reach and (best is None or d2 < best[0]):
                return None, boss.x, boss.y
        return None if best is None else best[1:]
