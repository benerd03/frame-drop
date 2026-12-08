"""v1~v2 풀 저장소: 열마다 파이썬 리스트 하나(struct of arrays).

인덱스 i의 적은 x[i], y[i], hp[i], kind[i], radius[i], uid[i]로 이루어진다.
uid는 적마다 하나뿐인 번호다(swap-remove로 인덱스가 바뀌어도 같은 적을 알아보기 위함).
v3의 numpy 풀도 같은 열 이름과 메서드를 갖도록 맞춘다.
삭제는 마지막 원소를 빈 자리로 옮기는 방식(swap-remove)이라 순서가 바뀔 수 있다.
"""
import heapq


class EnemyPool:
    def __init__(self, types):
        self.types = types  # kind 인덱스 → Enemy 하위 클래스
        self.x = []
        self.y = []
        self.hp = []
        self.kind = []
        self.radius = []
        self.uid = []
        self._next_uid = 0

    def _cols(self):
        return (self.x, self.y, self.hp, self.kind, self.radius, self.uid)

    @property
    def count(self):
        return len(self.x)

    def spawn(self, kind, x, y, hp=None):
        """hp를 주지 않으면 종류의 기본 HP. (5분마다 HP ×1.5는 Spawner가 hp로 넘긴다)"""
        t = self.types[kind]
        self.x.append(x)
        self.y.append(y)
        self.hp.append(t.hp if hp is None else hp)
        self.kind.append(kind)
        self.radius.append(t.radius)
        self.uid.append(self._next_uid)
        self._next_uid += 1

    def remove_dead(self):
        """HP가 0 이하인 적을 지우고, 죽은 적의 (x, y, kind) 목록을 돌려준다(경험치 드롭용)."""
        cols = self._cols()
        hp = self.hp
        dead = []
        # 뒤에서부터 돌면 옮겨 오는 마지막 원소는 이미 확인한 살아 있는 적이다.
        for i in range(len(hp) - 1, -1, -1):
            if hp[i] <= 0:
                dead.append((self.x[i], self.y[i], self.kind[i]))
                for col in cols:
                    col[i] = col[-1]
                    col.pop()
        return dead

    def find_k_nearest(self, x, y, k, max_range):
        """(x, y)에서 max_range 안의 가까운 적 인덱스를 가까운 순으로 최대 k개."""
        limit = max_range * max_range
        xs, ys = self.x, self.y
        found = []
        for i in range(len(xs)):
            dx = xs[i] - x
            dy = ys[i] - y
            d2 = dx * dx + dy * dy
            if d2 <= limit:
                found.append((d2, i))
        if k == 1:
            return [min(found)[1]] if found else []
        return [i for _, i in heapq.nsmallest(k, found)]

    def clear(self):
        for col in self._cols():
            col.clear()


class ProjectilePool:
    """인덱스 i의 투사체: x, y, vx, vy, life(남은 수명), damage, pierce(남은 명중 수), kind, radius, last_hit."""

    def __init__(self, types):
        self.types = types
        self.x = []
        self.y = []
        self.vx = []
        self.vy = []
        self.life = []
        self.damage = []
        self.pierce = []
        self.kind = []
        self.radius = []
        self.last_hit = []  # 마지막으로 맞힌 적의 uid (관통탄이 같은 적을 두 번 맞히지 않게)

    def _cols(self):
        return (self.x, self.y, self.vx, self.vy, self.life,
                self.damage, self.pierce, self.kind, self.radius, self.last_hit)

    @property
    def count(self):
        return len(self.x)

    def spawn(self, kind, x, y, vx, vy, damage, pierce):
        t = self.types[kind]
        self.x.append(x)
        self.y.append(y)
        self.vx.append(vx)
        self.vy.append(vy)
        self.life.append(t.lifetime)
        self.damage.append(damage)
        self.pierce.append(pierce)
        self.kind.append(kind)
        self.radius.append(t.radius)
        self.last_hit.append(-1)

    def remove_dead(self):
        """수명이 끝났거나 명중 횟수를 다 쓴 투사체를 지운다."""
        cols = self._cols()
        life, pierce = self.life, self.pierce
        removed = 0
        for i in range(len(life) - 1, -1, -1):
            if life[i] <= 0 or pierce[i] <= 0:
                for col in cols:
                    col[i] = col[-1]
                    col.pop()
                removed += 1
        return removed

    def clear(self):
        for col in self._cols():
            col.clear()
