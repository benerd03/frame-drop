"""GDD v2.7 드론 그림: 마지막 발사 기억, 렌더러 전용(EffectPool·LOAD 영향 없음), 벤치마크는 그대로."""
import pygame

import config
from core.scene import PlayScene
from engine import load_engine
from entities.enemies import SLIME
from skills.drone import Drone
from systems.load_monitor import count_objects


def _scene_with_drone():
    scene = PlayScene(load_engine("v1"), 42)
    scene.skills = [Drone(1)]
    scene.enemies.spawn(SLIME, 200, 0)
    return scene


def test_drone_remembers_last_shot_and_faces_target():
    scene = _scene_with_drone()
    scene.elapsed = 1.5
    scene.skills[0].update(config.SIM_DT, scene)
    shot = scene.skills[0].last_shots[0]
    assert shot is not None
    t, angle, hx, hy = shot
    assert t == 1.5 and (hx, hy) == (200, 0)
    assert scene.skills[0].facing(0) == angle


def test_drone_visuals_do_not_touch_effects_or_load():
    scene = _scene_with_drone()
    scene.skills[0].update(config.SIM_DT, scene)
    before = (scene.effects.count, count_objects(scene))
    pygame.init()
    r = load_engine("v1").Renderer(pygame.Surface((config.SCREEN_W, config.SCREEN_H)))
    r.draw_world(scene)  # 삼각형·총구 섬광·궤적선
    assert (scene.effects.count, count_objects(scene)) == before


def _render(play_visuals, scene):
    pygame.init()
    screen = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    r = load_engine("v1").Renderer(screen)
    r.play_visuals = play_visuals
    r.draw_world(scene)
    return pygame.image.tobytes(screen, "RGB")


def test_muzzle_flash_only_in_play_mode():
    scene = _scene_with_drone()
    scene.skills[0].update(config.SIM_DT, scene)
    ox, oy = scene.camera.offset
    x, y = scene.skills[0].positions(scene.player.x, scene.player.y)[0]
    a = scene.skills[0].facing(0)
    import math
    s = config.DRONE_TRI_SIZE + 4
    px, py = int(x + ox + math.cos(a) * s), int(y + oy + math.sin(a) * s)

    pygame.init()
    screen = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    r = load_engine("v1").Renderer(screen)
    r.draw_world(scene)
    assert tuple(screen.get_at((px, py)))[:3] == config.COLOR_FLASH
    scene.elapsed += config.DRONE_MUZZLE_TIME + 0.01  # 섬광이 끝난 뒤
    r.draw_world(scene)
    assert tuple(screen.get_at((px, py)))[:3] != config.COLOR_FLASH


def test_bench_mode_draws_drones_as_before():
    # 벤치마크 그림(원 드론)은 드론이 쏜 기록이 있어도 바뀌지 않는다.
    a = _scene_with_drone()
    b = _scene_with_drone()
    b.skills[0].update(config.SIM_DT, b)
    b.projectiles.clear()                  # 탄은 빼고 드론 그림만 비교
    a.skills[0].angle = b.skills[0].angle  # update가 궤도 각도도 돌리므로 맞춘다
    assert b.skills[0].last_shots[0] is not None
    assert _render(False, a) == _render(False, b)
