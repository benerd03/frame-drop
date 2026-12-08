import bisect
import math


def nearest_targets(scene, x, y, count, max_range):
    """(x, y)에서 max_range 안의 가까운 적(중간보스 포함) 위치를 가까운 순으로 최대 count개."""
    enemies = scene.enemies
    targets = [(enemies.x[i], enemies.y[i]) for i in enemies.find_k_nearest(x, y, count, max_range)]
    boss = scene.boss
    if boss is not None:
        d2 = (boss.x - x) ** 2 + (boss.y - y) ** 2
        if d2 <= max_range * max_range:
            dists = [(tx - x) ** 2 + (ty - y) ** 2 for tx, ty in targets]
            targets.insert(bisect.bisect_right(dists, d2), (boss.x, boss.y))
            del targets[count:]
    return targets


def fire_at_nearest(scene, x, y, count, max_range, kind, speed, damage, pierce):
    """(x, y)에서 max_range 안의 가까운 적 count마리에게 1발씩 쏜다. 노린 위치 목록을 돌려준다(빈 목록 = 안 쏨).

    사거리 안의 적이 count보다 적으면 있는 적에게만 쏜다. 중간보스도 적으로 노린다.
    """
    targets = nearest_targets(scene, x, y, count, max_range)
    for tx, ty in targets:
        dx = tx - x
        dy = ty - y
        d = math.hypot(dx, dy)
        if d > 1e-6:
            dx /= d
            dy /= d
        else:
            dx, dy = 1.0, 0.0
        scene.projectiles.spawn(kind, x, y, dx * speed, dy * speed, damage, pierce)
    return targets


class Skill:
    """자동 발동 스킬. Lv1~Lv5."""

    key = "skill"
    name = "스킬"
    max_level = 5
    # level_desc[0]은 Lv1 기본 효과, level_desc[n]은 Lv(n+1)에서 바뀌는 점
    level_desc = ("",) * 5

    def __init__(self, level=1):
        self.level = level
        self.timer = 0.0  # 다음 발동까지 남은 시간(초)

    def level_up(self):
        self.level = min(self.level + 1, self.max_level)

    def tick_ready(self, dt):
        """쿨타임을 dt만큼 줄이고, 지금 발동할 수 있으면 True.

        발동하면 호출한 쪽이 timer += 쿨타임을 한다. 발동 못 하면 timer는 0에 머물러
        조건이 맞는 즉시 발동한다. 0.7초 쿨이면 정확히 42스텝마다 발동한다.
        """
        if self.timer > 0:
            self.timer -= dt
        if self.timer > 1e-9:
            return False
        if self.timer < 0:
            self.timer = 0.0 if self.timer > -1e-9 else self.timer
        return True

    def update(self, dt, scene):
        raise NotImplementedError

    def load_count(self):
        """LOAD에 상시로 세는 개체 수(드론 등). 기본 0."""
        return 0

    def shapes(self, scene):
        """그릴 도형 목록: (x, y, 반지름, 색, 두께) — 두께 0이면 채운 원. 렌더러가 버전별로 그린다."""
        return ()
