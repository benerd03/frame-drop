"""경험치와 레벨, 데이터 조각."""
import math

import config
from entities.pickup import DataFragment


def xp_to_next(level):
    """Lv level → level+1 에 필요한 경험치 (5n)."""
    return config.XP_PER_LEVEL * level


class Experience:
    def __init__(self):
        self.level = 1
        self.xp = 0  # 현재 레벨에서 모은 경험치

    @property
    def needed(self):
        return xp_to_next(self.level)

    def add_levels(self, n):
        """레벨을 n 올린다(중간보스 보상). 모은 경험치는 그대로, 필요 경험치는 오른 레벨 기준."""
        self.level += n

    def add(self, amount):
        """경험치를 더하고, 이번에 오른 레벨 수를 돌려준다(연속 레벨업 대기열에 쌓는다)."""
        self.xp += amount
        gained = 0
        while self.xp >= self.needed:
            self.xp -= self.needed
            self.level += 1
            gained += 1
        return gained


class PickupField:
    """바닥에 떨어진 데이터 조각들. 사라지지 않는다."""

    kind = DataFragment

    def __init__(self):
        self.x = []
        self.y = []
        self.value = []

    @property
    def count(self):
        return len(self.x)

    def add(self, x, y, value):
        self.x.append(x)
        self.y.append(y)
        self.value.append(value)

    def update(self, dt, px, py, player_radius, absorb_radius):
        """흡수 반경 안의 조각을 끌어당기고, 플레이어 원과 겹친 조각을 먹는다. 먹은 경험치 합을 돌려준다."""
        xs, ys, vals = self.x, self.y, self.value
        absorb2 = absorb_radius * absorb_radius
        touch = player_radius + self.kind.radius
        touch2 = touch * touch
        step = self.kind.pull_speed * dt
        gained = 0
        for i in range(len(xs) - 1, -1, -1):
            dx = px - xs[i]
            dy = py - ys[i]
            d2 = dx * dx + dy * dy
            if d2 > absorb2:
                continue
            if d2 > touch2:
                d = math.sqrt(d2)
                move = min(step, d)
                xs[i] += dx / d * move
                ys[i] += dy / d * move
                dx = px - xs[i]
                dy = py - ys[i]
                d2 = dx * dx + dy * dy
            if d2 <= touch2:
                gained += vals[i]
                for col in (xs, ys, vals):  # 뒤에서부터 도는 swap-remove
                    col[i] = col[-1]
                    col.pop()
        return gained
