"""일반 적 스폰: 시작 초당 2마리, 30초마다 늘고 그 증가량도 30초마다 +0.3. 전체에 SPAWN_MULT(v2.12, 1.75)를 곱한다.
화면 밖 50~100 px 띠에서 생성.

5분마다 새로 생기는 적의 HP ×1.5 (이미 나와 있는 적과 보스에는 적용하지 않음).
"""
import config
from entities.enemies import ENEMY_TYPES, SLIME


class Spawner:
    def __init__(self, rng):
        self.rng = rng
        self.acc = 0.0  # 쌓인 스폰 몫(1 이상이면 한 마리)

    @staticmethod
    def rate(elapsed):
        """초당 스폰 수. k = 지난 30초 주기 수, (2 + k + 0.3·k(k−1)/2) × SPAWN_MULT.
        배율 1일 때 1:00 4.3, 3:00 12.5, 5:00 25.5, 8:00 54 (1.75면 각각 7.5, 21.9, 44.6, 94.5)."""
        k = int(elapsed // config.SPAWN_RATE_INTERVAL)
        return config.SPAWN_MULT * (config.SPAWN_RATE_START + config.SPAWN_RATE_STEP * k
                                    + config.SPAWN_RATE_ACCEL * k * (k - 1) / 2)

    @staticmethod
    def hp_mult(elapsed):
        """새로 생기는 일반 적의 HP 배율: 5분마다 ×1.5."""
        return config.ENEMY_HP_MULT ** int(elapsed // config.ENEMY_HP_INTERVAL)

    def update(self, dt, elapsed, pool, px, py):
        self.acc += self.rate(elapsed) * dt
        hp = ENEMY_TYPES[SLIME].hp * self.hp_mult(elapsed)
        while self.acc >= 1.0:
            self.acc -= 1.0
            x, y = self.spawn_position(px, py)
            pool.spawn(SLIME, x, y, hp)

    def spawn_position(self, cx, cy):
        """화면(중심 cx, cy) 가장자리 바깥 MIN~MAX px 띠 안의 무작위 위치."""
        hw = config.SCREEN_W / 2
        hh = config.SCREEN_H / 2
        inner_w = hw + config.SPAWN_MARGIN_MIN
        inner_h = hh + config.SPAWN_MARGIN_MIN
        outer_w = hw + config.SPAWN_MARGIN_MAX
        outer_h = hh + config.SPAWN_MARGIN_MAX
        uniform = self.rng.uniform
        while True:  # 바깥 사각형에서 뽑고 안쪽 사각형이면 다시 뽑는다
            x = uniform(-outer_w, outer_w)
            y = uniform(-outer_h, outer_h)
            if abs(x) > inner_w or abs(y) > inner_h:
                return cx + x, cy + y
