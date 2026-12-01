"""방화벽: 피해를 막는 실드. 막을 수 있는 칸은 재생 주기마다 한 칸씩 다시 찬다.

- 얻는 순간 가득 차 있고, 가득 차 있는 동안에는 재생 타이머가 멈춘다.
- Lv3에서 막는 횟수가 늘면 늘어난 칸은 레벨업 즉시 채운다.
- 막을 때도 0.5초 무적. Lv5는 막을 때 반경 100 px 안의 적을 바깥쪽으로 150 px 밀어낸다.
- 재생 주기에는 오버클럭 배율을 곱한다.
"""
import config
from entities.effect import FirewallRipple
from skills.base import Skill


class Firewall(Skill):
    key = "firewall"
    name = "방화벽"
    level_desc = (
        "피해 1회를 막는 실드, 10초마다 재생",
        "재생 8초",
        "2회 막음",
        "재생 6초",
        "막을 때 주변 넉백",
    )

    def __init__(self, level=1):
        super().__init__(level)
        self.charges = self.stats[0]

    @property
    def stats(self):
        """(막는 횟수, 재생 주기, 넉백 여부)"""
        return config.FIREWALL_LEVELS[self.level]

    def level_up(self):
        """막는 횟수가 늘면 늘어난 칸은 즉시 채운다 (GDD v1.7)."""
        old_max = self.stats[0]
        super().level_up()
        self.charges += max(0, self.stats[0] - old_max)

    def update(self, dt, scene):
        max_charges, period, _ = self.stats
        if self.charges >= max_charges:
            self.timer = 0.0  # 가득 차 있으면 재생 타이머 멈춤
            return
        if self.timer <= 0:  # 방금 빈 칸이 생겼으면 재생 시작
            self.timer = period * scene.player.cooldown_mult
        self.timer -= dt
        if self.timer <= 1e-9:
            self.charges += 1
            self.timer = 0.0

    def block(self, scene):
        """실드로 피해 1회를 막는다. 칸이 없으면 False."""
        if self.charges <= 0:
            return False
        self.charges -= 1
        player = scene.player
        player.invuln = config.PLAYER_INVULN_TIME
        scene.effects.spawn(FirewallRipple(player.x, player.y))
        if self.stats[2]:
            scene.engine.knockback(scene.enemies, player.x, player.y,
                                   config.FIREWALL_KNOCKBACK_RADIUS,
                                   config.FIREWALL_KNOCKBACK_DISTANCE)
        return True

    def shapes(self, scene):
        p = scene.player
        r = p.radius + 5
        return [(p.x, p.y, r + 4 * k, config.COLOR_SHIELD, 2) for k in range(self.charges)]
