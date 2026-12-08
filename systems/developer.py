"""개발자(중간보스) 흐름: 평소 → 등장 연출(흔들림 1초) → 보스전 → 처치 보상.

보스는 1개뿐이라 보스와 관련된 충돌은 버전 교체 대상(engine/)이 아니라 여기서 모든 버전이 같은 코드로 한다.
"""
import math

import config
from entities.boss import DeveloperBoss
from entities.effect import HitFlash

IDLE = "idle"
INTRO = "intro"
FIGHT = "fight"


class Developer:
    def __init__(self):
        self.state = IDLE
        self.intro_timer = 0.0
        self.order = 0      # 지금까지 등장한 횟수
        self.boss = None
        # 안전장치(GDD v2.10): 시작·마지막 처치 뒤 게임 시간. BOSS_FORCE_TIME이 지나면 경고 뒤 강제 등장
        self.since_last = 0.0
        self.warn_timer = 0.0   # > 0이면 경고 문구 표시 중
        self.cooldown = 0.0     # 재정비(GDD v2.13): > 0이면 LOAD 판정으로는 등장하지 않음. 처치 때 120초

    @property
    def spawning_allowed(self):
        """등장 연출과 보스전 중에는 일반 적 스폰을 멈춘다."""
        return self.state == IDLE

    def begin(self, scene):
        """보스 등장 판정 통과: 스폰을 멈추고 흔들림을 시작한다."""
        if self.state != IDLE:
            return
        self.warn_timer = 0.0  # 경고 중 LOAD 판정이 먼저 통과해도 경고는 끝낸다
        self.state = INTRO
        self.intro_timer = config.BOSS_INTRO_TIME
        scene.load.start_boss()

    @property
    def load_trigger_allowed(self):
        """LOAD 100% 판정으로 등장할 수 있는지. 처치 뒤 재정비 중에는 아니다(안전장치·F6는 별도)."""
        return self.cooldown <= 0

    def tick_force(self, dt, scene):
        """PlayScene.step에서만 부른다(벤치마크는 부르지 않음). 재정비 시간을 줄이고, 평소 상태의 게임 시간을 재다가
        BOSS_FORCE_TIME이 지나면 경고 BOSS_FORCE_WARN_TIME초 뒤 begin(). 최종보스 시각 이후로는 걸지 않는다."""
        if self.state != IDLE:
            return
        if self.cooldown > 0:
            self.cooldown -= dt
            if self.cooldown < 1e-9:
                self.cooldown = 0.0
        if self.warn_timer > 0:
            self.warn_timer -= dt
            if self.warn_timer <= 1e-9:
                self.warn_timer = 0.0
                self.begin(scene)
            return
        self.since_last += dt
        if self.since_last >= config.BOSS_FORCE_TIME - 1e-9:
            # 경고 + 등장 연출이 끝나는 시각이 15:00을 넘으면 걸지 않는다(최종보스 우선, GDD)
            if scene.elapsed + config.BOSS_FORCE_WARN_TIME + config.BOSS_INTRO_TIME < config.FINAL_BOSS_TIME:
                self.warn_timer = config.BOSS_FORCE_WARN_TIME

    def shake_offset(self):
        """그림에만 더하는 화면 흔들림(px). 시간에 대한 사인이라 난수를 쓰지 않는다."""
        if self.state != INTRO:
            return 0.0, 0.0
        t = self.intro_timer
        a = config.BOSS_SHAKE_AMPLITUDE
        return a * math.sin(t * 97.0), a * math.cos(t * 71.0)

    def update(self, dt, scene):
        """update_world 안에서 스텝마다 한 번. 플레이어에게 닿은 피해(보스 몸·보스 탄 중 최대)를 돌려준다."""
        if self.state == INTRO:
            self.intro_timer -= dt
            if self.intro_timer <= 1e-9:
                self._spawn_boss(scene)
            return 0
        if self.state != FIGHT:
            return 0

        boss = self.boss
        if not boss.alive:  # 스텝 사이에 죽은 경우(포맷)
            self._on_killed(scene)
            return 0
        boss.update(dt, scene)
        for x, y in self._player_projectiles_vs_boss(scene.projectiles, boss):
            scene.effects.spawn(HitFlash(x, y))
        touch = self._boss_vs_player(scene, boss)

        bullets = scene.boss_bullets
        scene.engine.move_projectiles(bullets, dt)
        touch = max(touch, self._bullets_vs_player(bullets, scene.player))
        bullets.remove_dead()

        if not boss.alive:
            self._on_killed(scene)
        return touch

    def _spawn_boss(self, scene):
        self.order += 1
        p = scene.player
        y = p.y - (config.SCREEN_H / 2 + config.BOSS_SPAWN_MARGIN)
        self.boss = DeveloperBoss(self.order, p.x, y)
        self.state = FIGHT

    @staticmethod
    def _player_projectiles_vs_boss(pool, boss):
        """플레이어 탄이 보스에 맞으면 피해를 주고 명중 수를 하나 쓴다. 관통탄은 보스를 두 번 맞히지 않는다.

        명중 위치 목록을 돌려준다.
        """
        bx, by, br, uid = boss.x, boss.y, boss.radius, boss.uid
        hits = []
        xs, ys, rs, dmgs, pierce, life, last = (pool.x, pool.y, pool.radius, pool.damage,
                                                pool.pierce, pool.life, pool.last_hit)
        for i in range(len(xs)):
            if pierce[i] <= 0 or life[i] <= 0 or last[i] == uid:
                continue
            dx = xs[i] - bx
            dy = ys[i] - by
            rr = rs[i] + br
            if dx * dx + dy * dy < rr * rr:
                boss.take_damage(dmgs[i])
                pierce[i] -= 1
                last[i] = uid
                hits.append((xs[i], ys[i]))
        return hits

    @staticmethod
    def _boss_vs_player(scene, boss):
        p = scene.player
        dx = boss.x - p.x
        dy = boss.y - p.y
        rr = boss.radius + p.radius
        return boss.contact_damage if dx * dx + dy * dy < rr * rr else 0

    @staticmethod
    def _bullets_vs_player(pool, player):
        """플레이어에게 닿은 보스 탄은 사라진다. 닿은 탄 중 가장 큰 피해를 돌려준다."""
        xs, ys, rs, dmgs, pierce = pool.x, pool.y, pool.radius, pool.damage, pool.pierce
        px, py, pr = player.x, player.y, player.radius
        best = 0
        for i in range(len(xs)):
            if pierce[i] <= 0:
                continue
            dx = xs[i] - px
            dy = ys[i] - py
            rr = rs[i] + pr
            if dx * dx + dy * dy < rr * rr:
                pierce[i] = 0
                if dmgs[i] > best:
                    best = dmgs[i]
        return best

    def _on_killed(self, scene):
        """화면의 일반 적·투사체·보스 탄 전부 제거(경험치 없음), LOAD_CAP ×1.5, 증강 창 3번, 스폰 재개."""
        self.boss = None
        self.state = IDLE
        self.since_last = 0.0
        self.cooldown = config.BOSS_COOLDOWN_TIME
        scene.enemies.clear()
        scene.projectiles.clear()
        scene.boss_bullets.clear()
        scene.load.on_boss_killed()
        scene.grant_levels(config.BOSS_LEVELUPS)
