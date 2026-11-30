"""고정 시드 결정성: 같은 시드와 같은 입력이면 같은 장면이 나와야 한다.

화면 없이 PlayScene.step()만 돌린다.
"""
import math

import pytest

import config
from core.scene import PlayScene
from engine import SUPPORTED_VERSIONS, load_engine

STEPS = 1800  # 30초 (레벨업이 여러 번 일어나도록)


def scripted_move(frame):
    """원을 그리며 이동하는 고정 입력(-1/0/1)."""
    a = frame / 60 * 0.5
    return round(-math.sin(a)), round(math.cos(a))


def snapshot(scene):
    e, p, pl = scene.enemies, scene.projectiles, scene.player
    return {
        "player": (pl.x, pl.y, pl.hp, pl.max_hp, pl.invuln),
        "level": (scene.exp.level, scene.exp.xp),
        "skills": [(type(s).__name__, s.level) for s in scene.skills],
        "passives": [(type(q).__name__, q.level) for q in scene.passives],
        "pickups": (list(scene.pickups.x), list(scene.pickups.y)),
        "enemies": (list(e.x), list(e.y), list(e.hp), list(e.kind)),
        "projectiles": (list(p.x), list(p.y), list(p.vx), list(p.vy), list(p.life)),
        "kills": scene.kills,
        "frame": scene.frame,
    }


def run(version, seed, steps=STEPS):
    """레벨업 창이 뜨면 항상 첫 선택지를 고른다."""
    scene = PlayScene(load_engine(version), seed)
    for f in range(steps):
        if scene.game_over:
            break
        while scene.menu is not None:
            scene.choose(0)
        scene.step(config.SIM_DT, scripted_move(f))
    return scene


@pytest.mark.parametrize("version", SUPPORTED_VERSIONS)
def test_same_seed_same_scene(version):
    a = run(version, 42)
    b = run(version, 42)
    assert a.enemies.count > 0 and a.kills > 0  # 장면에 실제로 무언가 일어났는지
    assert snapshot(a) == snapshot(b)


@pytest.mark.parametrize("version", SUPPORTED_VERSIONS)
def test_different_seed_different_scene(version):
    assert snapshot(run(version, 42)) != snapshot(run(version, 43))
