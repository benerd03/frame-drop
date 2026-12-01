"""LOAD 계산과 보스 등장 판정, 개발자 상태 (GDD "LOAD와 보스")."""
import pytest

import config
from core.scene import PlayScene
from engine import load_engine
from skills.drone import Drone
from systems.load_monitor import LoadMonitor, count_objects


def test_load_formula():
    m = LoadMonitor()
    m.update(200)
    assert m.cap == 400 and m.value == pytest.approx(50.0)


def test_count_objects_enemies_projectiles_drones_not_pickups():
    scene = PlayScene(load_engine("v1"), 1)
    scene.skills.append(Drone(4))  # 드론 3대
    for i in range(5):
        scene.enemies.spawn(0, 100.0 * i, 0.0)
    scene.projectiles.spawn(0, 0.0, 0.0, 1.0, 0.0, 10, 1)
    scene.pickups.add(0.0, 0.0, 1)
    assert count_objects(scene) == 5 + 1 + 3


def test_boss_ready_after_30_frames_at_100():
    m = LoadMonitor()
    for _ in range(config.LOAD_TRIGGER_FRAMES - 1):
        m.update(400)
    assert not m.boss_ready
    m.update(400)
    assert m.boss_ready


def test_drop_below_100_resets_counter():
    m = LoadMonitor()
    for _ in range(29):
        m.update(500)
    m.update(399)
    for _ in range(29):
        m.update(400)
    assert not m.boss_ready


def test_boss_fight_freezes_gauge_and_no_trigger():
    m = LoadMonitor()
    m.start_boss()
    for _ in range(100):
        m.update(10)
    assert m.display_value == 100.0
    assert m.state[0] == "보스전"
    m.update(1000)
    assert not m.boss_ready and m.value == pytest.approx(250.0)


def test_cap_grows_after_boss_kill():
    m = LoadMonitor()
    m.start_boss()
    m.on_boss_killed()
    assert m.cap == pytest.approx(600.0)
    m.on_boss_killed()
    assert m.cap == pytest.approx(900.0)
    assert not m.boss_fight


@pytest.mark.parametrize("objects,label", [
    (0, "평온"), (199, "평온"), (200, "불안"), (319, "불안"), (320, "패닉"), (399, "패닉"), (500, "패닉"),
])
def test_developer_state(objects, label):
    m = LoadMonitor()
    m.update(objects)
    assert m.state[0] == label


def test_display_value_capped_at_100():
    m = LoadMonitor()
    m.update(800)
    assert m.display_value == 100.0
