"""GDD v2.10 중간보스 안전장치: 시작·마지막 처치 뒤 3분 동안 LOAD 판정이 없으면 경고 3초 뒤 강제 등장."""
import pygame

import config
from bench.benchmark import BenchScene
from core.scene import PlayScene
from engine import load_engine
from systems.developer import FIGHT, IDLE, INTRO

DT = config.SIM_DT


def _tick(scene, seconds):
    for _ in range(round(seconds / DT)):
        scene.developer.tick_force(DT, scene)
        scene.elapsed += DT


def test_warning_after_3_minutes_then_boss():
    scene = PlayScene(load_engine("v1"), 42)
    dev = scene.developer
    _tick(scene, config.BOSS_FORCE_TIME - 1.0)
    assert dev.warn_timer == 0 and dev.state == IDLE
    _tick(scene, 1.0)
    assert dev.warn_timer > 0 and dev.state == IDLE          # 경고 중에는 아직 평소 상태(스폰 계속)
    assert dev.spawning_allowed
    _tick(scene, config.BOSS_FORCE_WARN_TIME - 0.1)
    assert dev.state == IDLE
    _tick(scene, 0.2)
    assert dev.state == INTRO and dev.warn_timer == 0 and scene.load.boss_fight
    for _ in range(round(config.BOSS_INTRO_TIME / DT) + 1):
        dev.update(DT, scene)
    assert dev.state == FIGHT and dev.order == 1


def test_timer_restarts_after_boss_killed():
    scene = PlayScene(load_engine("v1"), 42)
    dev = scene.developer
    _tick(scene, 100.0)
    dev.begin(scene)                       # LOAD 판정으로 등장(시계는 처치 때 다시 시작)
    for _ in range(round(config.BOSS_INTRO_TIME / DT) + 1):
        dev.update(DT, scene)
    dev.boss.hp = 0
    dev.update(DT, scene)
    assert dev.state == IDLE and dev.since_last == 0.0
    while scene.menu is not None:
        scene.choose(0)
    _tick(scene, config.BOSS_FORCE_TIME - 1.0)
    assert dev.warn_timer == 0
    _tick(scene, 1.0)
    assert dev.warn_timer > 0


def test_load_trigger_during_warning_ends_warning():
    scene = PlayScene(load_engine("v1"), 42)
    _tick(scene, config.BOSS_FORCE_TIME)
    assert scene.developer.warn_timer > 0
    scene.developer.begin(scene)
    assert scene.developer.warn_timer == 0 and scene.developer.state == INTRO


def test_no_forced_boss_at_or_after_final_boss_time():
    scene = PlayScene(load_engine("v1"), 42)
    scene.elapsed = config.FINAL_BOSS_TIME - 2.0   # 경고 3초 + 연출 1초면 15:00을 넘김
    scene.developer.since_last = config.BOSS_FORCE_TIME
    _tick(scene, 1.0)
    assert scene.developer.warn_timer == 0 and scene.developer.state == IDLE


def test_step_runs_safety_timer_but_bench_does_not():
    play = PlayScene(load_engine("v1"), 42)
    bench = BenchScene(load_engine("v1"), 42)
    bench.set_target(10)
    for _ in range(60):
        play.step(DT)
        bench.step(DT)
    assert play.developer.since_last > 0.9
    assert bench.developer.since_last == 0.0 and bench.developer.warn_timer == 0


def test_warning_text_drawn_only_while_warning():
    pygame.init()
    from ui import hud
    scene = PlayScene(load_engine("v1"), 42)
    a = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    b = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    hud.draw_hud(a, scene)
    scene.developer.warn_timer = 2.5
    hud.draw_hud(b, scene)
    band = (config.SCREEN_W // 2 - 300, 120, 20, 40)
    assert pygame.image.tobytes(a.subsurface(band), "RGB") != pygame.image.tobytes(b.subsurface(band), "RGB")


# ── GDD v2.13 재정비(처치 뒤 120초 LOAD 판정 쿨다운) ──────────────────

def _kill_boss(scene):
    dev = scene.developer
    dev.begin(scene)
    for _ in range(round(config.BOSS_INTRO_TIME / DT) + 1):
        dev.update(DT, scene)
    dev.boss.hp = 0
    dev.update(DT, scene)
    while scene.menu is not None:
        scene.choose(0)


def _overload(scene):
    """LOAD 100% 이상: 바닥 조각으로 채운다(흡수 반경 밖). 스폰과 무관하게 판정만 본다."""
    need = int(scene.load.cap / config.LOAD_PER_PICKUP) + 10
    for i in range(need):
        scene.pickups.add(5000.0 + i, 5000.0, 1)


def test_first_boss_has_no_cooldown():
    scene = PlayScene(load_engine("v1"), 42)
    assert scene.developer.cooldown == 0 and scene.developer.load_trigger_allowed
    _overload(scene)
    for _ in range(config.LOAD_TRIGGER_FRAMES + 1):
        scene.step(DT)
    assert scene.developer.state == INTRO


def test_no_load_trigger_for_120s_after_kill_then_allowed():
    scene = PlayScene(load_engine("v1"), 42)
    _kill_boss(scene)
    dev = scene.developer
    assert dev.cooldown == config.BOSS_COOLDOWN_TIME and not dev.load_trigger_allowed
    _overload(scene)
    scene.spawner.update = lambda *a, **k: None   # 적 스폰 없이 판정만
    for _ in range(round((config.BOSS_COOLDOWN_TIME - 1.0) / DT)):
        scene.step(DT)
    assert scene.load.value >= 100 and dev.state == IDLE and dev.cooldown > 0
    for _ in range(round(1.5 / DT)):
        scene.step(DT)
    assert dev.cooldown == 0 and dev.state in (INTRO, FIGHT)  # 재정비가 끝나면 LOAD 판정으로 등장


def test_cooldown_does_not_change_safety_timer_from_kill():
    scene = PlayScene(load_engine("v1"), 42)
    _kill_boss(scene)
    dev = scene.developer
    _tick(scene, config.BOSS_COOLDOWN_TIME)
    assert dev.cooldown == 0 and dev.warn_timer == 0
    _tick(scene, config.BOSS_FORCE_TIME - config.BOSS_COOLDOWN_TIME)
    assert dev.warn_timer > 0     # 안전장치는 그대로 처치 시점부터 180초


def test_cooldown_label_drawn_only_during_cooldown():
    pygame.init()
    from ui import hud
    scene = PlayScene(load_engine("v1"), 42)
    a = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    b = pygame.Surface((config.SCREEN_W, config.SCREEN_H))
    hud.draw_hud(a, scene)
    scene.developer.cooldown = 90.0
    hud.draw_hud(b, scene)
    area = (config.SCREEN_W - 420, 44, 300, 26)   # 개발자 상태 글자 왼쪽
    assert pygame.image.tobytes(a.subsurface(area), "RGB") != pygame.image.tobytes(b.subsurface(area), "RGB")
