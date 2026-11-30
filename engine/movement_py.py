"""v1~v2 이동: 파이썬 반복문."""
import math


def move_enemies(pool, px, py, dt, slow_radius=0.0, slow=0.0):
    """모든 적을 플레이어 쪽으로 직선 추적시킨다.

    플레이어에게서 slow_radius 안에 있는 적은 속도가 (1 - slow)배가 된다(해킹).
    """
    xs, ys, kinds, types = pool.x, pool.y, pool.kind, pool.types
    slow_mult = 1.0 - slow
    for i in range(len(xs)):
        dx = px - xs[i]
        dy = py - ys[i]
        d = math.hypot(dx, dy)
        if d > 1e-6:
            step = types[kinds[i]].speed * dt / d
            if d <= slow_radius:
                step *= slow_mult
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


def knockback(pool, x, y, radius, distance):
    """(x, y)에서 radius 안에 중심이 있는 적을 바깥쪽으로 distance만큼 밀어낸다(방화벽 Lv5)."""
    xs, ys = pool.x, pool.y
    r2 = radius * radius
    for i in range(len(xs)):
        dx = xs[i] - x
        dy = ys[i] - y
        d2 = dx * dx + dy * dy
        if d2 > r2:
            continue
        if d2 > 0.0:
            d = math.sqrt(d2)
            xs[i] += dx / d * distance
            ys[i] += dy / d * distance
        else:
            xs[i] += distance
