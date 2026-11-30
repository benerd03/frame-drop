"""일반 적 스폰: 시작 초당 2마리, 30초마다 +1. 화면 밖 50~100 px 띠에서 생성."""
import config
from entities.enemies import SLIME


class Spawner:
    def __init__(self, rng):
        self.rng = rng
        self.acc = 0.0  # 쌓인 스폰 몫(1 이상이면 한 마리)

    @staticmethod
    def rate(elapsed):
        steps = int(elapsed // config.SPAWN_RATE_INTERVAL)
        return config.SPAWN_RATE_START + config.SPAWN_RATE_STEP * steps

    def update(self, dt, elapsed, pool, px, py):
        self.acc += self.rate(elapsed) * dt
        while self.acc >= 1.0:
            self.acc -= 1.0
            x, y = self.spawn_position(px, py)
            pool.spawn(SLIME, x, y)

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
