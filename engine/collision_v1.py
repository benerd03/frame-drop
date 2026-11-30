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
