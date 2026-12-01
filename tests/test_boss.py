"""중간보스: 차수 강화, 탄 상한, 등장 판정, 처치 보상, 조준 (GDD "LOAD와 보스")."""
import pytest

import config
from core.scene import PlayScene
from engine import load_engine
from entities.boss import DeveloperBoss
from entities.projectile import BOSS_BULLET
from skills.base import nearest_targets
from systems.developer import FIGHT, INTRO
from systems.load_monitor import count_objects

DT = config.SIM_DT


def new_scene(seed=1):
    return PlayScene(load_engine("v1"), seed)


@pytest.mark.parametrize("k,hp,mult,coffee", [
    (1, 500, 1.00, 12), (2, 1000, 1.15, 16), (3, 1500, 1.30, 20), (4, 2000, 1.45, 24), (6, 3000, 1.75, 24),
])
def test_boss_scaling_by_order(k, hp, mult, coffee):
    b = DeveloperBoss(k, 0.0, 0.0)
    assert b.max_hp == hp
    assert b.contact_damage == pytest.approx(15 * mult)
    assert b.bullet_damage == pytest.approx(8 * mult)
    assert b.bullet_speed == pytest.approx(250 * mult)
    assert b.coffee_count == coffee


def test_boss_bullet_cap_60():
    scene = new_scene()
    pool = scene.boss_bullets
    for _ in range(55):
        pool.spawn(BOSS_BULLET, 0.0, 0.0, 1.0, 0.0, 8, 1)
    DeveloperBoss(1, 0.0, 0.0).fire_coffee(pool)  # 12발 중 5발만 생긴다
    assert pool.count == 60


def test_hotfix_three_bullets_aimed_at_player():
    scene = new_scene()
    b = DeveloperBoss(1, 0.0, -100.0)
    b.fire_hotfix(scene.boss_bullets, 0.0, 0.0)
    vx, vy = scene.boss_bullets.vx, scene.boss_bullets.vy
    assert scene.boss_bullets.count == 3
    assert vx[1] == pytest.approx(0.0, abs=1e-9) and vy[1] == pytest.approx(250.0)  # 가운데 발은 정조준
    assert vx[0] == pytest.approx(-vx[2])


def fill_load(scene, n=400):
    """사거리(750 px) 밖에 적을 깔아 LOAD를 100%로 만든다."""
    for i in range(n):
        scene.enemies.spawn(0, 1000.0 + (i % 20) * 22, (i // 20) * 22 - 200.0)


def test_boss_appears_after_30_frames_at_load_100_then_intro_1s():
    scene = new_scene()
    fill_load(scene)
    for _ in range(config.LOAD_TRIGGER_FRAMES - 1):
        scene.step(DT)
    assert scene.developer.state != INTRO
    scene.step(DT)
    assert scene.developer.state == INTRO and scene.boss is None
    count = scene.enemies.count
    for _ in range(60):
        scene.step(DT)
    assert scene.developer.state == FIGHT and scene.boss is not None
    assert scene.enemies.count <= count  # 연출·보스전 중에는 스폰하지 않는다
    # 플레이어 화면 위쪽 바깥 60 px에서 등장(그 뒤 1스텝 이동)
    assert scene.boss.y == pytest.approx(scene.player.y - (config.SCREEN_H / 2 + 60), abs=2)
    assert scene.load.display_value == 100.0


def start_fight(scene):
    scene.developer.begin(scene)
    for _ in range(60):
        scene.step(DT)
    assert scene.boss is not None


def test_boss_kill_rewards():
    scene = new_scene()
    start_fight(scene)
    scene.enemies.spawn(0, 300.0, 0.0)
    scene.boss_bullets.spawn(BOSS_BULLET, 500.0, 500.0, 0.0, 0.0, 8, 1)
    scene.boss.hp = 0
    kills_before = scene.kills
    scene.step(DT)
    assert scene.boss is None and scene.developer.spawning_allowed
    assert scene.enemies.count == 0 and scene.projectiles.count == 0 and scene.boss_bullets.count == 0
    assert scene.kills == kills_before and scene.pickups.count == 0  # 경험치 없음
    assert scene.load.cap == pytest.approx(600.0)
    assert scene.exp.level == 4 and scene.pending_levelups == 3 and scene.menu is not None
    for _ in range(3):
        scene.choose(0)
    assert scene.menu is None and scene.exp.needed == 20


def test_second_boss_is_stronger():
    scene = new_scene()
    start_fight(scene)
    scene.boss.hp = 0
    scene.step(DT)
    while scene.menu is not None:
        scene.choose(0)
    start_fight(scene)
    assert scene.boss.order == 2 and scene.boss.max_hp == 1000


def test_skills_target_boss_and_load_counts_boss():
    scene = new_scene()
    start_fight(scene)
    scene.enemies.clear()
    b = scene.boss
    assert nearest_targets(scene, scene.player.x, scene.player.y, 3, 750) == [(b.x, b.y)]
    assert count_objects(scene) == 1 + scene.projectiles.count + scene.boss_bullets.count


def test_player_bullet_damages_boss_and_boss_bullet_hurts_player():
    scene = new_scene()
    start_fight(scene)
    b = scene.boss
    hp = b.hp
    scene.projectiles.spawn(0, b.x, b.y, 0.0, 0.0, 10, 1)
    scene.boss_bullets.spawn(BOSS_BULLET, scene.player.x, scene.player.y, 0.0, 0.0, 8, 1)
    scene.step(DT)
    assert b.hp <= hp - 10
    assert scene.player.hp == scene.player.max_hp - 8
