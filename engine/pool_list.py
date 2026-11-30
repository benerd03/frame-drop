"""v1~v2 풀 저장소: 열마다 파이썬 리스트 하나(struct of arrays).

인덱스 i의 적은 x[i], y[i], hp[i], kind[i], radius[i]로 이루어진다.
v3의 numpy 풀도 같은 열 이름과 메서드를 갖도록 맞춘다.
삭제는 마지막 원소를 빈 자리로 옮기는 방식(swap-remove)이라 순서가 바뀔 수 있다.
"""


class EnemyPool:
    def __init__(self, types):
        self.types = types  # kind 인덱스 → Enemy 하위 클래스
        self.x = []
        self.y = []
        self.hp = []
        self.kind = []
        self.radius = []

    @property
    def count(self):
        return len(self.x)

    def spawn(self, kind, x, y):
        t = self.types[kind]
        self.x.append(x)
        self.y.append(y)
        self.hp.append(t.hp)
        self.kind.append(kind)
        self.radius.append(t.radius)

    def remove_dead(self):
        """HP가 0 이하인 적을 지우고, 지운 수를 돌려준다."""
        cols = (self.x, self.y, self.hp, self.kind, self.radius)
        hp = self.hp
        removed = 0
        # 뒤에서부터 돌면 옮겨 오는 마지막 원소는 이미 확인한 살아 있는 적이다.
        for i in range(len(hp) - 1, -1, -1):
            if hp[i] <= 0:
                for col in cols:
                    col[i] = col[-1]
                    col.pop()
                removed += 1
        return removed

    def clear(self):
        for col in (self.x, self.y, self.hp, self.kind, self.radius):
            col.clear()
