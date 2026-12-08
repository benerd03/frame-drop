"""GDD v2.7 밸런스: 스킬 Lv1~4 강화(Lv5 고정), 스폰 가속, 5분마다 적 HP ×1.5, 피격 흰색."""
import pygame
import pytest

import config
from engine import load_engine
from entities.enemies import ENEMY_TYPES, SLIME
from systems.spawner import Spawner


def test_lv5_unchanged_for_benchmark():
    # 벤치마크는 패킷 샷 Lv5 + 드론 Lv5 고정이다. 이 값이 바뀌면 v1 측정이 무효가 된다.
    assert config.PACKET_LEVELS[5] == (3, 15, 2, 0.7)
    assert config.DRONE_LEVELS[5] == (3, 0.5, 14)


def _packet_dps(lv):
    shots, dmg, _, cd = config.PACKET_LEVELS[lv]
    return shots * dmg / cd


def _drone_dps(lv):
    n, interval, dmg = config.DRONE_LEVELS[lv]
    return n * dmg / interval


@pytest.mark.parametrize("dps", (_packet_dps, _drone_dps))
def test_lv1_dps_doubled_and_rises_to_lv5(dps):
    assert dps(1) == pytest.approx(20.0)  # v2.6까지 10
    values = [dps(lv) for lv in range(1, 6)]
    assert values == sorted(values)


def test_spawn_rate_accelerates():
    rate = Spawner.rate
    assert rate(0) == 2.0
    assert rate(30) == 3.0
    assert rate(60) == pytest.approx(4.3)
    assert rate(180) == pytest.approx(12.5)
    assert rate(300) == pytest.approx(25.5)
    gaps = [rate(30 * (k + 1)) - rate(30 * k) for k in range(16)]
    assert gaps == sorted(gaps) and gaps[-1] > gaps[0]


def test_enemy_hp_mult_every_5_minutes():
    assert Spawner.hp_mult(299.9) == 1.0
    assert Spawner.hp_mult(300.0) == 1.5
    assert Spawner.hp_mult(600.0) == pytest.approx(2.25)


def test_spawner_applies_hp_mult_to_new_enemies_only():
    eng = load_engine("v1")
    pool = eng.EnemyPool(ENEMY_TYPES)
    pool.spawn(SLIME, 0, 0)
    import random
    sp = Spawner(random.Random(1))
    sp.update(1.0, 300.0, pool, 0, 0)  # 5:00, 초당 25.5마리 → 1초에 25마리
    base = ENEMY_TYPES[SLIME].hp
    assert pool.hp[0] == base                                  # 이미 있던 적은 그대로
    assert pool.count > 1 and all(h == base * 1.5 for h in pool.hp[1:])


class _Scene:
    """렌더러가 읽는 것만 둔 가짜 장면."""

    def __init__(self, eng):
        from core.camera import Camera
        from entities.effect import EffectPool
        from entities.player import Player
        from entities.projectile import BOSS_PROJECTILE_TYPES, PROJECTILE_TYPES
        from systems.developer import Developer
        from systems.experience import PickupField
        self.camera = Camera()
        self.developer = Developer()
        self.pickups = PickupField()
        self.enemies = eng.EnemyPool(ENEMY_TYPES)
        self.boss = None
        self.player = Player()
        self.projectiles = eng.ProjectilePool(PROJECTILE_TYPES)
        self.boss_bullets = eng.ProjectilePool(BOSS_PROJECTILE_TYPES)
        self.skills = []
        self.effects = EffectPool()
        self.elapsed = 0.0


def _pixel(screen, scene, i):
    ox, oy = scene.camera.offset
    return tuple(screen.get_at((int(scene.enemies.x[i] + ox), int(scene.enemies.y[i] + oy))))[:3]


def test_hit_white_for_0_08_seconds_then_back():
    pygame.init()
    screen = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    eng = load_engine("v1")
    r = eng.Renderer(screen)
    scene = _Scene(eng)
    scene.enemies.spawn(SLIME, 100, 0)
    scene.enemies.spawn(SLIME, -100, 0)
    r.draw_world(scene)
    scene.enemies.hp[0] -= 3          # 0번만 맞음
    scene.elapsed = 1 / 60
    r.draw_world(scene)
    assert _pixel(screen, scene, 0) == config.COLOR_HIT_WHITE
    assert _pixel(screen, scene, 1) != config.COLOR_HIT_WHITE  # 일반 플레이는 도트(GDD v2.9)
    scene.elapsed = 1 / 60 + 0.05     # 아직 0.08초 안
    r.draw_world(scene)
    assert _pixel(screen, scene, 0) == config.COLOR_HIT_WHITE
    scene.elapsed = 1 / 60 + 0.1      # 0.08초 지남
    r.draw_world(scene)
    assert _pixel(screen, scene, 0) != config.COLOR_HIT_WHITE


def test_hit_white_off_draws_like_before():
    pygame.init()
    screen = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    eng = load_engine("v1")
    r = eng.Renderer(screen)
    r.play_visuals = False  # 벤치마크 설정
    scene = _Scene(eng)
    scene.enemies.spawn(SLIME, 100, 0)
    r.draw_world(scene)
    scene.enemies.hp[0] -= 3
    scene.elapsed = 1 / 60
    r.draw_world(scene)
    assert _pixel(screen, scene, 0) == config.COLOR_SLIME
    assert r._hit_at == {}
