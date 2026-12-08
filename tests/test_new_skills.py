"""GDD v2.8 과전류·서버 폭격 규칙."""
import pytest

import config
from core.scene import PlayScene
from engine import load_engine
from entities.boss import DeveloperBoss
from entities.effect import BombBeam, BombRipple, BombWarning, HitFlash, Zap
from entities.enemies import SLIME
from skills.overcurrent import Overcurrent
from skills.server_bombard import ServerBombard

DT = config.SIM_DT


def _scene(skill, enemies):
    scene = PlayScene(load_engine("v1"), 42)
    scene.skills = [skill]
    for x, y in enemies:
        scene.enemies.spawn(SLIME, x, y, 100)  # 한 번에 안 죽게 HP 100
    return scene


def _damage(scene):
    return [100 - h for h in scene.enemies.hp]


# ── 과전류 ─────────────────────────────────────────
def test_overcurrent_first_target_within_300():
    scene = _scene(Overcurrent(1), [(350, 0)])
    scene.skills[0].update(DT, scene)
    assert _damage(scene) == [0]
    assert scene.skills[0].timer == 0  # 대상이 없으면 쿨타임이 돌지 않는다
    scene.enemies.x[0] = 250
    scene.skills[0].update(DT, scene)
    assert _damage(scene) == [12]
    assert scene.skills[0].timer == pytest.approx(2.0)


def test_overcurrent_chain_150_no_rehit_and_count():
    # 0 → 100 → 200 → 300 → 500(직전에서 200이라 끊김). Lv1 연쇄 3
    scene = _scene(Overcurrent(1), [(100, 0), (200, 0), (300, 0), (400, 0)])
    scene.skills[0].update(DT, scene)
    assert _damage(scene) == [12, 12, 12, 0]       # 3마리에서 멈춤
    scene = _scene(Overcurrent(5), [(100, 0), (200, 0), (300, 0), (500, 0)])
    scene.skills[0].update(DT, scene)
    assert _damage(scene) == [18, 18, 18, 0]       # 300 → 500은 150 밖이라 끊김
    scene = _scene(Overcurrent(5), [(100, 0), (130, 0)])
    scene.skills[0].update(DT, scene)
    assert _damage(scene) == [18, 18]              # 두 마리 사이를 오가며 겹쳐 맞지 않는다


def test_overcurrent_effects_zap_plus_flash_per_hit():
    scene = _scene(Overcurrent(1), [(100, 0), (200, 0)])
    scene.skills[0].update(DT, scene)
    kinds = [type(e) for e in scene.effects.items]
    assert kinds.count(Zap) == 1 and kinds.count(HitFlash) == 2


def test_overcurrent_hits_boss():
    scene = _scene(Overcurrent(1), [(200, 0)])
    boss = DeveloperBoss(1, 100, 0)  # (차수, x, y)
    scene.developer.boss = boss
    hp = boss.hp
    scene.skills[0].update(DT, scene)
    assert boss.hp == hp - 12 and _damage(scene) == [12]


# ── 서버 폭격 ───────────────────────────────────────
def test_bombard_targets_on_screen_and_lands_after_warning():
    # 화면(1280×720) 밖 적은 고르지 않는다
    scene = _scene(ServerBombard(1), [(200, 0), (2000, 0)])
    sk = scene.skills[0]
    sk.update(DT, scene)
    assert [type(e) for e in scene.effects.items] == [BombWarning]
    assert _damage(scene) == [0, 0]
    scene.enemies.x[0] = 260  # 예고 중 60 px 이동해도 반경 80 안이면 맞는다(위치는 쏠 때 고정)
    steps = round(config.BOMBARD_WARN_TIME / DT)
    for _ in range(steps - 1):
        sk.update(DT, scene)
    assert _damage(scene) == [0, 0]
    sk.update(DT, scene)
    assert _damage(scene) == [30, 0]
    kinds = [type(e) for e in scene.effects.items]
    assert BombBeam in kinds and BombRipple in kinds


def test_bombard_no_target_waits_and_distinct_spots():
    scene = _scene(ServerBombard(5), [])
    scene.skills[0].update(DT, scene)
    assert scene.skills[0].timer == 0 and scene.effects.count == 0
    scene = _scene(ServerBombard(5), [(100, 0), (-100, 0)])
    scene.skills[0].update(DT, scene)
    spots = sorted((round(s[1]), round(s[2])) for s in scene.skills[0].pending)
    assert spots == [(-100, 0), (100, 0)]  # 3곳이지만 적이 2마리라 2곳, 서로 다른 적


def test_bombard_random_does_not_touch_spawn_rng():
    a = _scene(ServerBombard(1), [(100, 0), (-100, 0), (0, 100)])
    b = _scene(ServerBombard(1), [(100, 0), (-100, 0), (0, 100)])
    a.skills[0].update(DT, a)
    assert a.rng.getstate() == b.rng.getstate()
