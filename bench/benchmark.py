"""벤치마크 모드 (GDD "벤치마크 모드").

    python main.py --bench --version v1 --seed 42 [--stages 100,500] [--profile]

- 플레이어는 무적, 원점 중심 반지름 50 px 원을 플레이어 속도로 돈다. 카메라는 원점 고정.
- 스킬은 패킷 샷 Lv5 + 공격 드론 Lv5. 적은 글리치 슬라임만, 단계별 목표 수를 강제로 유지한다.
- 보스, 게임 타이머, 레벨업, 경험치, 패시브, 일회용은 끈다.
- 화면 프레임 1번 = 시뮬레이션 1스텝(고정 dt). 단계마다 120프레임 버리고 600프레임 측정.
- 결과: bench/results/<버전>_<YYYYMMDD-HHMM>.csv (실행 1번에 1개)
"""
import cProfile
import csv
import math
import time
from datetime import datetime
from pathlib import Path

import pygame

import config
from core.scene import PlayScene
from engine import load_engine
from entities.enemies import SLIME
from skills.drone import Drone
from skills.packet_shot import PacketShot
from systems.load_monitor import count_objects
from ui import hud
from ui.debug import FrameStats, draw_debug

CSV_COLUMNS = ("version", "n_objects", "total_objects", "avg_fps", "avg_frame_ms", "low1_fps")


class BenchScene(PlayScene):
    """사람 입력 없이 매번 똑같이 도는 장면."""

    def __init__(self, engine, seed=config.BENCH_SEED):
        super().__init__(engine, seed)
        self.skills = [PacketShot(5), Drone(5)]
        self.player.invincible = True
        self.camera.follow(0.0, 0.0)  # 원점 고정
        self.orbit_angle = 0.0
        self.target = 0
        self._place_player()

    def _place_player(self):
        r = config.BENCH_ORBIT_RADIUS
        self.player.x = r * math.cos(self.orbit_angle)
        self.player.y = r * math.sin(self.orbit_angle)

    def set_target(self, n):
        """단계 시작: 목표 적 수를 바꾸고 바로 채운다(있던 적은 그대로 둔다)."""
        self.target = n
        self.refill()

    def refill(self):
        """죽은 만큼 화면 밖 50~100 px 띠에서 바로 다시 생성한다."""
        enemies = self.enemies
        for _ in range(self.target - enemies.count):
            # 카메라(원점) 기준 띠. 일반 플레이는 플레이어 기준이지만 벤치마크는 카메라가 고정이다.
            x, y = self.spawner.spawn_position(0.0, 0.0)
            enemies.spawn(SLIME, x, y)

    def step(self, dt, move=(0, 0)):
        # 원 둘레 속도 = 플레이어 이동 속도(200 px/초)
        self.orbit_angle += self.player.speed / config.BENCH_ORBIT_RADIUS * dt
        self._place_player()
        self.kills += len(self.update_world(dt))
        self.refill()
        self.load.update(count_objects(self))  # LOAD 계산은 켠다(보스 판정은 하지 않음)
        self.frame += 1


def summarize(version, n_objects, frame_times, object_counts):
    """측정 구간 하나를 CSV 한 줄(dict)로. frame_times는 초 단위."""
    n = len(frame_times)
    avg_ms = 1000.0 * sum(frame_times) / n
    worst = sorted(frame_times, reverse=True)[:max(1, math.ceil(n * 0.01))]
    low1_ms = 1000.0 * sum(worst) / len(worst)
    return {
        "version": version,
        "n_objects": n_objects,
        "total_objects": round(sum(object_counts) / len(object_counts), 1),
        "avg_fps": round(1000.0 / avg_ms, 2),
        "avg_frame_ms": round(avg_ms, 3),
        "low1_fps": round(1000.0 / low1_ms, 2),
    }


def result_path(version, now=None, results_dir=config.BENCH_RESULTS_DIR):
    now = now or datetime.now()
    return Path(results_dir) / f"{version}_{now:%Y%m%d-%H%M}.csv"


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


class Aborted(Exception):
    pass


def _measure_stage(scene, n, screen, renderer, stats, version):
    """단계 하나를 돌리고 측정 구간의 (프레임 시간 목록, 오브젝트 수 목록)을 돌려준다."""
    scene.set_target(n)
    total = config.BENCH_WARMUP_FRAMES + config.BENCH_MEASURE_FRAMES
    frame_times, counts = [], []
    report_every = max(1, total // 10)
    t_prev = time.perf_counter()
    for f in range(total):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                raise Aborted
        scene.step(config.SIM_DT)
        objects = scene.load.objects  # 이번 스텝 끝의 count_objects 값
        renderer.draw_world(scene)
        phase = "warmup" if f < config.BENCH_WARMUP_FRAMES else "measure"
        hud.draw_bench_hud(screen, scene, f"BENCH {version}  {n} enemies  {phase} {f + 1}/{total}")
        draw_debug(screen, stats, objects, version)
        pygame.display.flip()

        t_now = time.perf_counter()
        dt = t_now - t_prev  # 이벤트 + 스텝 + 그리기 + flip
        t_prev = t_now
        stats.add(dt)
        if f >= config.BENCH_WARMUP_FRAMES:
            frame_times.append(dt)
            counts.append(objects)
        if (f + 1) % report_every == 0:
            print(f"  [{n}] {f + 1}/{total} frames, last {dt * 1000:.1f} ms", flush=True)
    return frame_times, counts


def run_benchmark(version="v1", seed=config.BENCH_SEED, stages=config.BENCH_STAGES, profile=False):
    """벤치마크를 돌리고 CSV 경로를 돌려준다. 창을 닫아 중단하면 None."""
    pygame.init()
    pygame.display.set_caption(f"{config.TITLE} BENCH ({version})")
    screen = pygame.display.set_mode((config.SCREEN_W, config.SCREEN_H))
    engine = load_engine(version)
    renderer = engine.Renderer(screen)
    renderer.play_visuals = False  # 피격 흰색·드론 그림은 벤치마크에서 끈다(GDD v2.7, v1 측정 때 그림 유지)
    scene = BenchScene(engine, seed)
    stats = FrameStats()
    path = result_path(version)
    profiler = cProfile.Profile() if profile else None

    print(f"benchmark {version} seed={seed} stages={list(stages)}", flush=True)
    rows = []
    started = time.perf_counter()
    try:
        if profiler:
            profiler.enable()
        for n in stages:
            t0 = time.perf_counter()
            frame_times, counts = _measure_stage(scene, n, screen, renderer, stats, version)
            row = summarize(version, n, frame_times, counts)
            rows.append(row)
            print(f"stage {n}: {row} ({time.perf_counter() - t0:.0f} s)", flush=True)
    except Aborted:
        print("창을 닫아 벤치마크를 중단했다. CSV를 저장하지 않는다.")
        return None
    finally:
        if profiler:
            profiler.disable()
        pygame.quit()

    write_csv(path, rows)
    if profiler:
        profiler.dump_stats(str(path.with_suffix(".prof")))
    print(f"saved {path} (total {time.perf_counter() - started:.0f} s)")
    return path
