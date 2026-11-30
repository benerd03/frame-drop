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


def move_projectiles(pool, dt):
    xs, ys, vxs, vys, life = pool.x, pool.y, pool.vx, pool.vy, pool.life
    for i in range(len(xs)):
        xs[i] += vxs[i] * dt
        ys[i] += vys[i] * dt
        life[i] -= dt


def relocate_far_enemies(pool, px, py, distance):
    """플레이어에게서 distance 이상 멀어진 적을 플레이어 중심 점대칭 위치로 옮긴다."""
    xs, ys = pool.x, pool.y
    limit = distance * distance
    for i in range(len(xs)):
        dx = xs[i] - px
        dy = ys[i] - py
        if dx * dx + dy * dy >= limit:
            xs[i] = px - dx
            ys[i] = py - dy
