"""v1~v2 이동: 파이썬 반복문."""
import math


def move_enemies(pool, px, py, dt):
    """모든 적을 플레이어 쪽으로 직선 추적시킨다."""
    xs, ys, kinds, types = pool.x, pool.y, pool.kind, pool.types
    for i in range(len(xs)):
        dx = px - xs[i]
        dy = py - ys[i]
        d = math.hypot(dx, dy)
        if d > 1e-6:
            step = types[kinds[i]].speed * dt / d
            xs[i] += dx * step
            ys[i] += dy * step
