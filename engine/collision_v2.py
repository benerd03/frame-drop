"""v2 충돌: 공간 해싱(격자). v1(collision_v1)과 이름·인자·반환값이 같고, 결과도 비트 단위로 같다.

v1과 같은 결과를 내는 방법
- 겹치지 않는 쌍은 v1에서도 아무 일도 하지 않으므로 건너뛰어도 된다. 겹칠 수 있는 쌍만 격자로 찾고,
  찾은 쌍은 v1과 같은 순서(i 오름차순, 그 안에서 j 오름차순)와 같은 계산식으로 처리한다.
- separate_enemies는 밀어낸 위치가 곧바로 다음 쌍 검사에 쓰이는(순서 의존) 방식이다. 그래서
  · 적 j를 밀 때마다 격자 칸을 바로 고친다(격자는 언제나 지금 위치).
  · i가 밀려서 후보를 찾은 중심에서 SLACK보다 멀어지면, 남은 j(지금 j보다 큰 번호)의 후보를 다시 찾는다.
  · i의 검사 동안 움직이는 것은 i와 지금 처리 중인 j뿐이라, 위 두 가지로 겹치는 쌍을 놓치지 않는다.
- projectiles_vs_enemies 동안 적은 움직이지 않으므로 처음 만든 격자를 그대로 쓴다. 투사체마다 후보를 번호순으로 정렬해 v1과 같은 순서로 맞힌다(관통 수 제한 때문에 순서가 중요).
- enemies_vs_player, damage_in_radius는 점 하나와 모든 적을 한 번씩 보는 O(n)이라 격자를 만드는 비용(O(n))을 아낄 수 없다. v1 구현을 그대로 쓴다.
"""
import math

from engine.collision_v1 import damage_in_radius, enemies_vs_player  # noqa: F401  (O(n), v1과 같음)

CELL = 32.0        # 격자 한 칸(px). 슬라임 지름 20보다 크게
SLACK = CELL / 2   # i가 후보를 찾은 중심에서 이만큼 멀어지면 다시 찾는다


def _key(x, y):
    return (math.floor(x / CELL), math.floor(y / CELL))


def _build(xs, ys):
    grid = {}
    keys = []
    for i in range(len(xs)):
        k = _key(xs[i], ys[i])
        keys.append(k)
        cell = grid.get(k)
        if cell is None:
            grid[k] = [i]
        else:
            cell.append(i)
    return grid, keys


def _query(grid, x, y, reach):
    """(x, y)에서 reach 안에 있을 수 있는 칸들의 번호를 모두 모은다(정렬 안 함)."""
    x0 = math.floor((x - reach) / CELL)
    x1 = math.floor((x + reach) / CELL)
    y0 = math.floor((y - reach) / CELL)
    y1 = math.floor((y + reach) / CELL)
    out = []
    get = grid.get
    for cx in range(x0, x1 + 1):
        for cy in range(y0, y1 + 1):
            cell = get((cx, cy))
            if cell:
                out.extend(cell)
    return out


def separate_enemies(pool):
    """겹친 두 적을 겹친 거리의 절반씩 서로 반대 방향으로 밀어낸다. 한 스텝에 한 번. (v1과 같은 결과)"""
    xs, ys, rs = pool.x, pool.y, pool.radius
    n = len(xs)
    if n < 2:
        return
    rmax = max(rs)
    grid, keys = _build(xs, ys)
    for i in range(n):
        xi = xs[i]
        yi = ys[i]
        ri = rs[i]
        # i보다 작은 번호는 다시 후보가 되지 않으므로 격자에서 뺀다
        grid[keys[i]].remove(i)
        reach = ri + rmax + SLACK
        cx, cy = xi, yi
        cand = sorted(j for j in _query(grid, cx, cy, reach) if j > i)
        pos = 0
        while pos < len(cand):
            j = cand[pos]
            pos += 1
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
            k = _key(xs[j], ys[j])
            if k != keys[j]:  # j가 칸을 넘어가면 격자를 바로 고친다
                grid[keys[j]].remove(j)
                grid.setdefault(k, []).append(j)
                keys[j] = k
            ox = xi - cx
            oy = yi - cy
            if ox * ox + oy * oy > SLACK * SLACK:  # 축마다가 아니라 거리로 봐야 놓치지 않는다
                # i가 많이 밀렸다: 아직 안 본 j(> 지금 j)의 후보를 새 위치에서 다시 찾는다
                cx, cy = xi, yi
                cand = sorted(q for q in _query(grid, cx, cy, reach) if q > j)
                pos = 0
        xs[i] = xi
        ys[i] = yi


def projectiles_vs_enemies(ppool, epool):
    """투사체마다 겹친 적에게 피해를 준다. 명중할 때마다 pierce를 1 줄인다. (v1과 같은 결과)

    관통탄은 직전에 맞힌 적(uid)을 다시 맞히지 않는다.
    명중 위치(투사체 좌표) 목록을 돌려준다(명중 섬광용).
    """
    pxs, pys, prs, dmgs, pierce, life, last = (ppool.x, ppool.y, ppool.radius, ppool.damage,
                                               ppool.pierce, ppool.life, ppool.last_hit)
    exs, eys, ers, hps, uids = epool.x, epool.y, epool.radius, epool.hp, epool.uid
    hits = []
    if not exs or not pxs:
        return hits
    rmax = max(ers)
    grid, _ = _build(exs, eys)
    for p in range(len(pxs)):
        if pierce[p] <= 0 or life[p] <= 0:
            continue
        x = pxs[p]
        y = pys[p]
        r = prs[p]
        for e in sorted(_query(grid, x, y, r + rmax)):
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
