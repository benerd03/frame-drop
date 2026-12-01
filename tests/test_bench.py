"""벤치마크: 집계 계산과 장면 규칙(목표 수 유지, 결정성). 화면 없이 돌린다."""
import pytest

import config
from bench.benchmark import BenchScene, summarize
from engine import load_engine
from systems.load_monitor import count_objects


def test_summarize_average_and_low1():
    # 99프레임 10 ms + 1프레임 50 ms → 평균 10.4 ms, 가장 긴 1%(1프레임) = 50 ms
    times = [0.010] * 99 + [0.050]
    row = summarize("v1", 100, times, [100] * 50 + [110] * 50)
    assert row["avg_frame_ms"] == pytest.approx(10.4)
    assert row["avg_fps"] == pytest.approx(1000 / 10.4, abs=0.01)
    assert row["low1_fps"] == pytest.approx(20.0)
    assert row["total_objects"] == 105.0
    assert row["version"] == "v1" and row["n_objects"] == 100


def test_summarize_low1_uses_worst_one_percent_of_600():
    times = [0.010] * 594 + [0.020] * 6
    row = summarize("v1", 100, times, [1] * 600)
    assert row["low1_fps"] == pytest.approx(50.0)


def run_bench(seed, n=100, steps=180):
    scene = BenchScene(load_engine("v1"), seed)
    scene.set_target(n)
    for _ in range(steps):
        scene.step(config.SIM_DT)
    return scene


def test_bench_keeps_target_and_player_invincible():
    scene = run_bench(42)
    assert scene.enemies.count == 100
    assert scene.kills > 0                  # 실제로 적을 잡고 다시 채웠는지
    assert scene.player.hp == scene.player.max_hp
    assert scene.exp.level == 1 and scene.pickups.count == 0
    # 플레이어는 원점 중심 반지름 50 px 원 위
    assert (scene.player.x ** 2 + scene.player.y ** 2) ** 0.5 == pytest.approx(50.0)
    assert scene.effects.count > 0           # 명중 섬광도 똑같이 만든다
    assert count_objects(scene) == 100 + scene.projectiles.count + 3 + scene.effects.count  # 드론 3대


def test_bench_same_seed_same_scene():
    a, b = run_bench(42), run_bench(42)
    assert (a.enemies.x, a.enemies.y, a.kills) == (b.enemies.x, b.enemies.y, b.kills)
