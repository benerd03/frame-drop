"""v1 충돌: 모든 쌍을 검사하는 단순 반복문(O(n²))."""
import math


def separate_enemies(pool):
    """겹친 두 적을 겹친 거리의 절반씩 서로 반대 방향으로 밀어낸다. 한 스텝에 한 번."""
    xs, ys, rs = pool.x, pool.y, pool.radius
    n = len(xs)
    for i in range(n):
        xi = xs[i]
        yi = ys[i]
        ri = rs[i]
        for j in range(i + 1, n):
            dx = xs[j] - xi
            dy = ys[j] - yi
            rr = ri + rs[j]
            d2 = dx * dx + dy * dy
            if d2 >= rr * rr:
                continue
            if d2 > 0.0:
                d = math.sqrt(d2)
                nx = dx / d
                ny = dy / d
            else:  # 완전히 같은 위치: 정해진 방향으로 민다(결정성 유지)
                d = 0.0
                nx, ny = 1.0, 0.0
            push = (rr - d) * 0.5
            xi -= nx * push
            yi -= ny * push
            xs[j] += nx * push
            ys[j] += ny * push
        xs[i] = xi
        ys[i] = yi


def projectiles_vs_enemies(ppool, epool):
    """투사체마다 모든 적과 겹침을 검사해 피해를 준다. 명중할 때마다 pierce를 1 줄인다.

    관통탄은 직전에 맞힌 적(uid)을 다시 맞히지 않는다.
    명중 위치(투사체 좌표) 목록을 돌려준다(명중 섬광용).
    """
    pxs, pys, prs, dmgs, pierce, life, last = (ppool.x, ppool.y, ppool.radius, ppool.damage,
                                               ppool.pierce, ppool.life, ppool.last_hit)
    exs, eys, ers, hps, uids = epool.x, epool.y, epool.radius, epool.hp, epool.uid
    n_enemies = len(exs)
    hits = []
    for p in range(len(pxs)):
        if pierce[p] <= 0 or life[p] <= 0:
            continue
        x = pxs[p]
        y = pys[p]
        r = prs[p]
        for e in range(n_enemies):
            if hps[e] <= 0 or uids[e] == last[p]:
                continue
            dx = exs[e] - x
            dy = eys[e] - y
            rr = ers[e] + r
            if dx * dx + dy * dy < rr * rr:
                hps[e] -= dmgs[p]
                pierce[p] -= 1
                last[p] = uids[e]
                hits.append((x, y))
                if pierce[p] <= 0:
                    break
    return hits


def enemies_vs_player(pool, px, py, pr):
    """플레이어에게 닿은 적들의 접촉 피해 중 가장 큰 값(닿은 적이 없으면 0)."""
    xs, ys, rs, kinds, types = pool.x, pool.y, pool.radius, pool.kind, pool.types
    best = 0
    for i in range(len(xs)):
        dx = xs[i] - px
        dy = ys[i] - py
        rr = rs[i] + pr
        if dx * dx + dy * dy < rr * rr:
            dmg = types[kinds[i]].contact_damage
            if dmg > best:
                best = dmg
    return best


def damage_in_radius(pool, x, y, radius, damage):
    """(x, y)에서 radius 안에 중심이 있는 모든 적에게 피해를 준다. 맞힌 수를 돌려준다."""
    xs, ys, hps = pool.x, pool.y, pool.hp
    r2 = radius * radius
    hit = 0
    for i in range(len(xs)):
        dx = xs[i] - x
        dy = ys[i] - y
        if dx * dx + dy * dy <= r2:
            hps[i] -= damage
            hit += 1
    return hit
