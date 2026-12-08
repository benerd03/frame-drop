"""LOAD 계산 (GDD "LOAD와 보스").

LOAD = (적 + 투사체 + 드론 + 이펙트 + 바닥 데이터 조각 × 0.5) / LOAD_CAP × 100   (조각은 GDD v2.11)
해킹 범위처럼 상시 표시되는 것은 세지 않는다. 데이터 조각은 count_objects(F3·벤치마크 total_objects)에는
넣지 않고 LOAD 값에만 더한다.
"""
import config


def count_objects(scene):
    """LOAD에 세는 오브젝트 수. 벤치마크 CSV의 total_objects도 이 값이다."""
    return (scene.enemies.count
            + (1 if scene.boss is not None else 0)
            + scene.projectiles.count
            + scene.boss_bullets.count  # 보스 탄도 투사체로 센다
            + scene.effects.count       # 수명이 있는 이펙트만 (해킹 범위 같은 상시 표시는 제외)
            + sum(skill.load_count() for skill in scene.skills))


class LoadMonitor:
    """LOAD 값, 보스 등장 판정, 개발자 상태."""

    def __init__(self, cap=config.LOAD_CAP_START):
        self.cap = cap
        self.objects = 0        # count_objects 값(벤치마크 total_objects). 조각은 제외
        self.pickups = 0        # 바닥에 남은 데이터 조각 수
        self.value = 0.0        # 실제 LOAD(%). 100을 넘을 수 있다
        self.over_frames = 0    # LOAD 100% 이상이 이어진 시뮬레이션 프레임 수
        self.boss_fight = False

    def update(self, objects, pickups=0):
        """스텝마다 한 번. 보스전 중에도 값은 계산하지만 등장 판정은 하지 않는다.
        pickups = 바닥에 남은 데이터 조각 수(1개 = LOAD_PER_PICKUP). 벤치마크는 조각이 없어 0."""
        self.objects = objects
        self.pickups = pickups
        self.value = (objects + config.LOAD_PER_PICKUP * pickups) / self.cap * 100.0
        if self.boss_fight or self.value < 100.0:
            self.over_frames = 0
        else:
            self.over_frames += 1

    @property
    def boss_ready(self):
        return not self.boss_fight and self.over_frames >= config.LOAD_TRIGGER_FRAMES

    def start_boss(self):
        self.boss_fight = True
        self.over_frames = 0

    def on_boss_killed(self):
        self.boss_fight = False
        self.over_frames = 0
        self.cap *= config.LOAD_CAP_MULT

    @property
    def display_value(self):
        """HUD 게이지 값(0~100). 보스전 중에는 100에서 멈춘다."""
        return 100.0 if self.boss_fight else min(self.value, 100.0)

    @property
    def state(self):
        """(상태 글자, 색)"""
        if self.boss_fight:
            return config.LOAD_STATE_BOSS
        label, color = config.LOAD_STATES[0][1:]
        for low, name, c in config.LOAD_STATES:
            if self.value >= low:
                label, color = name, c
        return label, color
