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


def test_effects_count_in_load_and_expire():
    from entities.effect import FirewallRipple, HitFlash
    scene = PlayScene(load_engine("v1"), 1)
    scene.effects.spawn(HitFlash(0.0, 0.0))
    scene.effects.spawn(FirewallRipple(0.0, 0.0))
    assert count_objects(scene) == 2
    for _ in range(12):  # 0.2초
        scene.effects.update(config.SIM_DT)
    assert scene.effects.count == 1  # 섬광(0.2초)은 끝, 파문(0.3초)은 남음
    for _ in range(6):
        scene.effects.update(config.SIM_DT)
    assert scene.effects.count == 0


def test_firewall_block_makes_ripple():
    from skills.firewall import Firewall
    scene = PlayScene(load_engine("v1"), 1)
    scene.skills.append(Firewall())
    scene.hit_player(5)
    assert scene.player.hp == scene.player.max_hp and scene.effects.count == 1


def test_projectile_hit_makes_flash():
    scene = PlayScene(load_engine("v1"), 1)
    scene.enemies.spawn(0, 30.0, 0.0)
    scene.projectiles.spawn(0, 30.0, 0.0, 0.0, 0.0, 1, 1)
    scene.update_world(config.SIM_DT)
    assert scene.effects.count >= 1


def test_floor_pickups_add_half_each_to_load_but_not_object_count():
    """GDD v2.11: 바닥 조각 1개 = LOAD 0.5. count_objects(벤치마크 total_objects)에는 넣지 않는다."""
    m = LoadMonitor()
    m.update(200, 100)
    assert m.objects == 200 and m.value == pytest.approx((200 + 50) / 400 * 100)
    scene = PlayScene(load_engine("v1"), 1)
    for i in range(10):
        scene.pickups.add(1000.0 + i, 1000.0, 1)  # 흡수 반경 밖
    scene.step(config.SIM_DT)
    assert scene.load.pickups == 10
    assert scene.load.objects == count_objects(scene)
    assert scene.load.value == pytest.approx((count_objects(scene) + 5) / 400 * 100)


def test_pickups_alone_can_trigger_boss_and_drive_state():
    m = LoadMonitor()
    m.update(0, 400)                      # 조각 400개 = LOAD 50%
    assert m.value == pytest.approx(50.0) and m.state[0] == config.LOAD_STATES[1][1]
    for _ in range(config.LOAD_TRIGGER_FRAMES):
        m.update(100, 600)                # 100 + 300 = 400 → 100%
    assert m.boss_ready
