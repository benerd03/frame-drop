"""GDD v2.9 일반 플레이 도트 그림: 렌더러 전용, --bench(play_visuals False)는 원 그대로."""
import math

import pygame
import pytest

import config
from core.scene import PlayScene
from engine import load_engine
from systems.load_monitor import count_objects


@pytest.fixture(scope="module", autouse=True)
def _pg():
    pygame.init()


def _renderer(play):
    screen = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    r = load_engine("v1").Renderer(screen)
    r.play_visuals = play
    return r, screen


def _player_center(scene):
    ox, oy = scene.camera.offset
    return int(scene.player.x + ox), int(scene.player.y + oy)


def test_bench_player_is_circle():
    scene = PlayScene(load_engine("v1"), 42)
    r, screen = _renderer(False)
    r.draw_world(scene)
    assert screen.get_at(_player_center(scene))[:3] == config.COLOR_PLAYER


def test_play_player_is_sprite_48px():
    scene = PlayScene(load_engine("v1"), 42)
    r, screen = _renderer(True)
    r.draw_world(scene)
    cx, cy = _player_center(scene)
    assert screen.get_at((cx, cy))[:3] != config.COLOR_PLAYER
    # 원(r12)보다 넓은 곳까지 그림이 있다: 48 px 도트의 헤드셋(P #5BD7E3)
    colors = {tuple(screen.get_at((x, y))[:3]) for x in range(cx - 24, cx + 24) for y in range(cy - 24, cy + 24)}
    assert (0x5B, 0xD7, 0xE3) in colors


def _walk(scene, r, move, steps=6):
    for _ in range(steps):
        scene.step(config.SIM_DT, move)
        r.draw_world(scene)


def test_player_faces_left_when_moving_left_and_is_render_only():
    a = PlayScene(load_engine("v1"), 42)
    b = PlayScene(load_engine("v1"), 42)
    ra, _ = _renderer(True)
    rb, _ = _renderer(False)
    _walk(a, ra, (-1, 0))
    _walk(b, rb, (-1, 0))
    assert ra._p_left is True
    assert (a.player.x, a.player.y, count_objects(a)) == (b.player.x, b.player.y, count_objects(b))
    _walk(a, ra, (1, 0))
    assert ra._p_left is False


def _slime_scene(x):
    from entities.enemies import SLIME
    scene = PlayScene(load_engine("v1"), 42)
    scene.enemies.spawn(SLIME, x, 0)
    return scene


def test_bench_slime_is_circle_play_slime_is_sprite():
    ox, oy = _slime_scene(300).camera.offset
    for play in (False, True):
        scene = _slime_scene(300)
        r, screen = _renderer(play)
        r.draw_world(scene)
        c = tuple(screen.get_at((int(300 + ox), int(0 + oy)))[:3])
        # 원은 가운데까지 COLOR_SLIME, 도트는 가운데가 몸·그림자 등 handoff 팔레트 색
        assert (c == config.COLOR_SLIME) == (not play)


def test_slime_flips_toward_player_and_frames_stagger_by_uid():
    r, _ = _renderer(True)
    anim = r.enemy_anims[0]
    # 같은 시각이라도 uid가 다르면 다른 프레임
    assert anim.get(0 + 0) is not anim.get(0 + 1)
    # 플레이어 오른쪽(x > 플레이어 x)이면 반전 그림
    for x, flipped in ((300, True), (-300, False)):
        scene = _slime_scene(x)
        rr, screen = _renderer(True)
        rr.draw_world(scene)
        ox, oy = scene.camera.offset
        u = scene.enemies.uid[0]
        tick = int(scene.elapsed / config.ENEMY_ANIM_FRAME)
        surf = rr.enemy_anims[0].get(tick + u, flip=flipped)
        sw, sh = surf.get_size()
        left = round((x + ox) / 3) * 3 - sw // 2
        top = round(oy / 3) * 3 - sh // 2
        got = screen.subsurface((left, top, sw, sh)).copy()
        for px in range(sw):
            for py in range(sh):
                a = surf.get_at((px, py))
                if a.a:
                    assert got.get_at((px, py))[:3] == a[:3]


def test_hit_slime_uses_white_plate_with_outline():
    scene = _slime_scene(300)
    r, screen = _renderer(True)
    r.draw_world(scene)
    scene.enemies.hp[0] -= 1
    scene.elapsed = 1 / 60
    r.draw_world(scene)
    ox, oy = scene.camera.offset
    u = scene.enemies.uid[0]
    tick = int(scene.elapsed / config.ENEMY_ANIM_FRAME)
    surf = r.enemy_anims[0].get(tick + u, flip=True, white=True)
    sw, sh = surf.get_size()
    left = round((300 + ox) / 3) * 3 - sw // 2
    top = round(oy / 3) * 3 - sh // 2
    seen = set()
    for px in range(sw):
        for py in range(sh):
            a = surf.get_at((px, py))
            if a.a:
                got = tuple(screen.get_at((left + px, top + py))[:3])
                assert got == tuple(a[:3])
                seen.add(got)
    assert (255, 255, 255) in seen and (0x0B, 0x0D, 0x14) in seen  # 흰 몸 + 남은 외곽선


def test_pickup_diamond_in_play_circle_in_bench_and_xp_rule_kept():
    for play in (False, True):
        scene = PlayScene(load_engine("v1"), 42)
        scene.pickups.add(300, 0, 1)
        r, screen = _renderer(play)
        r.draw_world(scene)
        ox, oy = scene.camera.offset
        c = tuple(screen.get_at((int(300 + ox), int(oy)))[:3])
        assert (c == config.COLOR_PICKUP) == (not play)
        if play:
            left, top = round((300 + ox - 10.5) / 3) * 3, round((oy - 10.5) / 3) * 3
            assert left % 3 == 0 and top % 3 == 0
            assert tuple(screen.get_at((left + 9, top + 3))[:3]) == (0xBF, 0xF8, 0xFF)  # 3열 1행 C
    # 판정 반경은 그대로
    from entities.pickup import DataFragment
    assert DataFragment.radius == config.PICKUP_RADIUS == 5


def _hack_scene():
    from skills.hack import Hack
    scene = PlayScene(load_engine("v1"), 42)
    scene.skills = [Hack(3)]
    scene.skills[0].update(config.SIM_DT, scene)
    return scene


def test_hack_zone_purple_fill_and_dashes_rotate_in_play_only():
    radius = int(config.HACK_LEVELS[3][0])
    scene = _hack_scene()
    rb, sb = _renderer(False)
    rb.draw_world(scene)
    cx, cy = _player_center(scene)
    ring = [(int(cx + radius * math.cos(a / 90 * math.tau)), int(cy + radius * math.sin(a / 90 * math.tau)))
            for a in range(90)]
    # bench: 기존 초록 원 선
    assert any(tuple(sb.get_at(p)[:3]) == config.COLOR_HACK for p in ring)

    rp, sp = _renderer(True)
    rp.draw_world(scene)
    purple = config.COLOR_HACK_ZONE
    inside = tuple(sp.get_at((cx + radius // 2, cy + radius // 2))[:3])
    assert inside != tuple(config.COLOR_BG) and inside[2] > inside[1]  # 반투명 보라가 바탕에 섞임

    def dash_cells(surface):
        return {(x, y) for x in range(cx - radius - 6, cx + radius + 6)
                for y in range(cy - radius - 6, cy + radius + 6)
                if tuple(surface.get_at((x, y))[:3]) == purple}
    first = dash_cells(sp)
    assert first
    scene.elapsed += 1.0
    rp.draw_world(scene)
    assert dash_cells(sp) != first  # 시간이 지나면 점선이 돈다
