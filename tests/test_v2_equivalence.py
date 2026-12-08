"""M4-1: v2(공간 해싱)가 v1과 같은 이름·같은 반환값·같은 결과인지 확인한다.

v2는 GDD 모듈 조합 표대로 collision만 collision_v2이고 풀·이동·렌더링은 v1과 같은 모듈이다.
"""
import random

import config
from bench.benchmark import BenchScene
from engine import collision_v1, collision_v2, load_engine
from entities.enemies import ENEMY_TYPES, SLIME
from entities.projectile import PACKET, PROJECTILE_TYPES
from tests.test_determinism import run, snapshot


def test_same_engine_interface():
    v1, v2 = load_engine("v1"), load_engine("v2")
    assert set(vars(v1)) == set(vars(v2))
    for name in vars(v1):
        if name == "name":
            continue
        same_module = getattr(v1, name) is getattr(v2, name)
        # 충돌 함수만 바뀌고, 나머지(풀·이동·렌더링)는 v1과 같은 객체
        assert same_module == (name not in ("separate_enemies", "projectiles_vs_enemies"))


def _crowd(seed, n, spread, eng):
    """좁은 곳에 몰린 적 n마리. 반지름을 섞고, 똑같은 위치도 일부 넣는다."""
    rng = random.Random(seed)
    pool = eng.EnemyPool(ENEMY_TYPES)
    for _ in range(n):
        pool.spawn(SLIME, rng.uniform(-spread, spread), rng.uniform(-spread, spread))
    for i in range(0, n, 7):
        pool.radius[i] = rng.choice((7, 10, 13, 18))  # 작은 누수·슬라임·메모리 누수·레거시 코드 반지름
    for i in range(0, n - 1, 11):
        pool.x[i + 1], pool.y[i + 1] = pool.x[i], pool.y[i]
    return pool


def test_separate_enemies_matches_v1_bit_for_bit():
    eng = load_engine("v1")
    for seed in range(12):
        for n, spread in ((60, 40), (300, 120), (800, 300)):
            a = _crowd(seed, n, spread, eng)
            b = _crowd(seed, n, spread, eng)
            for _ in range(3):  # 같은 풀에 여러 번(밀린 위치에서 다시)
                collision_v1.separate_enemies(a)
                collision_v2.separate_enemies(b)
                assert a.x == b.x and a.y == b.y


def test_projectiles_vs_enemies_matches_v1():
    eng = load_engine("v1")
    for seed in range(10):
        rng = random.Random(seed)
        ea, eb = _crowd(seed, 300, 150, eng), _crowd(seed, 300, 150, eng)
        pa, pb = eng.ProjectilePool(PROJECTILE_TYPES), eng.ProjectilePool(PROJECTILE_TYPES)
        for _ in range(120):
            args = (PACKET, rng.uniform(-160, 160), rng.uniform(-160, 160), 1.0, 0.0,
                    rng.choice((5, 10, 15)), rng.choice((1, 2, 3)))
            pa.spawn(*args)
            pb.spawn(*args)
        ha = collision_v1.projectiles_vs_enemies(pa, ea)
        hb = collision_v2.projectiles_vs_enemies(pb, eb)
        assert ha == hb
        assert ea.hp == eb.hp and pa.pierce == pb.pierce and pa.last_hit == pb.last_hit


def test_play_scene_v1_equals_v2():
    # 일반 플레이 30초(레벨업 첫 선택지, 원 그리며 이동): 모든 상태가 같아야 한다
    assert snapshot(run("v1", 42)) == snapshot(run("v2", 42))


def test_bench_scene_v1_equals_v2():
    # 벤치마크 장면 500마리, 120스텝: 몰린 적의 밀어내기까지 같아야 한다
    scenes = []
    for version in ("v1", "v2"):
        s = BenchScene(load_engine(version), config.BENCH_SEED)
        s.set_target(500)
        for _ in range(120):
            s.step(config.SIM_DT)
        scenes.append(s)
    a, b = scenes
    assert (a.enemies.x, a.enemies.y, a.enemies.hp, a.kills) == (b.enemies.x, b.enemies.y, b.enemies.hp, b.kills)
    assert (a.projectiles.x, a.projectiles.y) == (b.projectiles.x, b.projectiles.y)
