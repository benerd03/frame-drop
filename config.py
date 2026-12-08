"""FRAME DROP 수치 모음. 값은 모두 docs/GDD.md의 가안이며, 플레이해 보며 여기서 조정한다.

M1 범위에서 쓰는 값만 둔다. 이후 마일스톤에서 필요한 값을 추가한다.
"""

# ── 화면 ─────────────────────────────────────────────
SCREEN_W = 1280
SCREEN_H = 720
FPS_LIMIT = 60
TITLE = "FRAME DROP"

# ── 시간 ─────────────────────────────────────────────
SIM_DT = 1.0 / 60.0          # 고정 시뮬레이션 dt
MAX_FRAME_TIME = 0.25        # 한 프레임에 누적할 최대 실제 시간(초). 멈춤 뒤 스텝 폭주 방지

# ── 플레이어 ─────────────────────────────────────────
PLAYER_MAX_HP = 100
PLAYER_SPEED = 200.0         # px/초
PLAYER_RADIUS = 12
PLAYER_INVULN_TIME = 0.5     # 피격 후 무적(초)
PLAYER_ABSORB_RADIUS = 80.0  # 경험치 흡수 반경

# ── 패시브(레벨당) ───────────────────────────────────
MEMORY_HP_PER_LEVEL = 20         # 메모리 증설: 최대 HP +20, 얻는 즉시 회복
OVERCLOCK_COOLDOWN_MULT = 0.92   # 오버클럭: 쿨타임 × 0.92^레벨 (곱셈)
COMPUTE_DAMAGE_PER_LEVEL = 0.10  # 연산 강화: 피해 +10% (합산)
FASTLINE_SPEED_PER_LEVEL = 0.08  # 고속 회선: 이동 속도 +8% (합산)
COLLECTOR_RADIUS_PER_LEVEL = 0.25  # 데이터 수집기: 흡수 반경 +25% (합산)

# ── 경험치·레벨업 ─────────────────────────────────────
XP_PER_LEVEL = 5             # Lv n → n+1 필요 경험치 = 5n
PICKUP_RADIUS = 5
PICKUP_PULL_SPEED = 400.0    # 흡수 반경 안 데이터 조각이 끌려오는 속도
MAX_SKILL_SLOTS = 6
RECOVER_HP_AMOUNT = 30       # 모두 만레벨일 때의 회복량
AUGMENT_CHOICES = 3
CONSUMABLE_CHANCE = 0.15     # 보관 칸이 비었을 때 선택지 1개가 일회용일 확률
FORMAT_BOSS_DAMAGE_RATIO = 0.10  # 포맷: 보스 최대 HP의 10% (연산 강화 미적용)
BACKUP_HEAL_RATIO = 0.5      # 백업 복원: 최대 HP의 50% 회복

# ── 적: 글리치 슬라임 ────────────────────────────────
SLIME_HP = 10
SLIME_SPEED = 70.0
SLIME_RADIUS = 10
SLIME_CONTACT_DAMAGE = 5

# ── 스폰 ─────────────────────────────────────────────
SPAWN_RATE_START = 2.0       # 초당 마리
SPAWN_RATE_STEP = 1.0        # 첫 증가량(초당 마리)
SPAWN_RATE_ACCEL = 0.3       # 증가량이 주기마다 이만큼 커진다: k번째 주기 뒤 2 + k + 0.3·k(k−1)/2
SPAWN_RATE_INTERVAL = 30.0   # 증가 주기(초)
SPAWN_MULT = 1.75            # 적 등장량 배율(GDD v2.12). 1.5~2 사이에서 조정. 적 HP·속도·경험치는 그대로, 벤치마크는 영향 없음
ENEMY_HP_MULT = 1.5          # 새로 생기는 일반 적 HP × 1.5^(경과 시간 // 300초)
ENEMY_HP_INTERVAL = 300.0
SPAWN_MARGIN_MIN = 50        # 화면 가장자리 바깥 띠(px)
SPAWN_MARGIN_MAX = 100
RELOCATE_DISTANCE = 1500.0   # 이 거리 이상 멀어지면 점대칭 위치로 재배치

# ── 스킬: 패킷 샷 ────────────────────────────────────
# 레벨별 (발 수, 피해, pierce=명중 가능한 적 수, 쿨타임). 관통 1회 = pierce 2
PACKET_LEVELS = {
    1: (1, 10, 1, 0.5),   # 초당 피해 20 (v2.7 전: 10)
    2: (2, 10, 1, 0.5),   # 40
    3: (2, 15, 1, 0.6),   # 50
    4: (2, 15, 2, 0.6),   # 50, 관통
    5: (3, 15, 2, 0.7),   # 64.3, 관통 — 벤치마크가 Lv5 고정이라 바꾸지 않는다
}
PACKET_SPEED = 500.0

# ── 스킬: 공격 드론 ──────────────────────────────────
# 레벨별 (드론 수, 사격 간격, 피해)
DRONE_LEVELS = {
    1: (1, 0.4, 8),    # 초당 피해 20 (v2.7 전: 10)
    2: (2, 0.45, 8),   # 35.6
    3: (2, 0.45, 11),  # 48.9
    4: (3, 0.5, 11),   # 66
    5: (3, 0.5, 14),   # 84 — 벤치마크가 Lv5 고정이라 바꾸지 않는다
}
# ── 스킬: 해킹 ───────────────────────────────────────
# 레벨별 (반경, 감속률, 초당 피해). 범위 판정은 적 중심이 반경 안에 있는지로 한다
HACK_LEVELS = {
    1: (120.0, 0.30, 0.0),
    2: (150.0, 0.30, 0.0),
    3: (150.0, 0.45, 0.0),
    4: (150.0, 0.45, 5.0),
    5: (200.0, 0.60, 5.0),
}
HACK_TICK = 0.5              # 피해 간격(초). 초당 5 = 0.5초마다 2.5
COLOR_HACK = (90, 200, 120)

# ── 스킬: 방화벽 ─────────────────────────────────────
# 레벨별 (막는 횟수, 재생 주기, Lv5 넉백 여부). 재생 주기에는 오버클럭 적용
FIREWALL_LEVELS = {
    1: (1, 10.0, False),
    2: (1, 8.0, False),
    3: (2, 8.0, False),
    4: (2, 6.0, False),
    5: (2, 6.0, True),
}
FIREWALL_KNOCKBACK_RADIUS = 100.0
FIREWALL_KNOCKBACK_DISTANCE = 150.0
COLOR_SHIELD = (110, 200, 255)
FIREWALL_RIPPLE_TIME = 0.3   # 막는 순간 파문(초)
FIREWALL_RIPPLE_RADIUS = 60  # 파문이 퍼지는 최대 반경(px)
HIT_FLASH_TIME = 0.2         # 명중 섬광(초)
HIT_WHITE_TIME = 0.08        # 피격된 적을 흰색으로 그리는 시간(초, ART.md 규칙 7). --bench에서는 끔
COLOR_HIT_WHITE = (255, 255, 255)
COLOR_FLASH = (255, 246, 176)  # #FFF6B0 전격·피격 섬광
SCREENSHOT_DIR = "screenshots"

# ── 스킬: 과전류 (GDD v2.8) ──────────────────────────
# 레벨별 (연쇄 수, 피해, 쿨타임)
OVERCURRENT_LEVELS = {
    1: (3, 12, 2.0),
    2: (4, 12, 2.0),
    3: (4, 18, 2.0),
    4: (4, 18, 1.4),
    5: (6, 18, 1.4),
}
OVERCURRENT_RANGE = 300.0        # 첫 대상: 플레이어에게서 이 거리 안의 가장 가까운 적(보스 포함)
OVERCURRENT_CHAIN_RANGE = 150.0  # 연쇄: 직전 대상에서 이 거리 안의 가장 가까운, 아직 안 맞은 적
ZAP_TIME = 0.15                  # 전격 지그재그 선(초)

# ── 스킬: 서버 폭격 (GDD v2.8) ───────────────────────
# 레벨별 (곳 수, 반경, 피해, 쿨타임)
BOMBARD_LEVELS = {
    1: (1, 80.0, 30, 4.0),
    2: (2, 80.0, 30, 4.0),
    3: (2, 110.0, 30, 4.0),
    4: (2, 110.0, 30, 3.0),
    5: (3, 110.0, 45, 3.0),
}
BOMBARD_WARN_TIME = 0.6          # 예고 원 뒤 착탄(위치는 쏠 때 고정)
BOMBARD_BEAM_TIME = 0.15         # 빛줄기
BOMBARD_RIPPLE_TIME = 0.3        # 파문 + 입자 6개

DRONE_ORBIT_RADIUS = 60.0
DRONE_ORBIT_SPEED = 1.0      # 초당 바퀴 수
DRONE_RADIUS = 6
COLOR_DRONE = (120, 255, 200)    # 벤치마크 그림(원) 그대로
# 일반 플레이 드론 그림 (GDD v2.7, ART.md 팔레트). 렌더러에서만 그리고 EffectPool·LOAD에는 넣지 않는다
COLOR_ALLY_SKILL = (91, 215, 227)   # #5BD7E3 아군 스킬: 드론 몸체, 패킷 샷 탄
COLOR_DRONE_SHOT = (191, 248, 255)  # #BFF8FF 드론 탄·탄 궤적선 (패킷 샷 탄과 구분)
DRONE_TRI_SIZE = 9                  # 삼각형 꼭짓점까지 거리(px)
DRONE_MUZZLE_TIME = 0.06            # 총구 섬광(초), #FFF6B0
DRONE_TRACER_TIME = 0.08            # 드론 → 명중 위치 궤적선(초)
DRONE_BULLET_LEN = 10               # 드론 탄을 진행 방향 짧은 선으로 그린 길이(px)
PACKET_LIFETIME = 1.5
PACKET_RANGE = PACKET_SPEED * PACKET_LIFETIME   # 750 px
PROJECTILE_RADIUS = 4

# ── LOAD와 개발자 상태 ───────────────────────────────
LOAD_CAP_START = 400
LOAD_PER_PICKUP = 0.5        # 바닥에 남은 데이터 조각 1개의 LOAD 몫(GDD v2.11). 오브젝트 수(total_objects)에는 넣지 않는다
LOAD_CAP_MULT = 1.5          # 중간보스를 잡을 때마다
LOAD_TRIGGER_FRAMES = 30     # LOAD 100% 이상이 이만큼 이어지면 중간보스(0.5초)
# (하한 %, 상태 글자, 게이지 색). 보스전 중에는 LOAD_STATE_BOSS
LOAD_STATES = (
    (0, "평온", (90, 220, 140)),
    (50, "불안", (242, 177, 59)),
    (80, "패닉", (232, 85, 58)),
)
LOAD_STATE_BOSS = ("보스전", (255, 59, 92))

# ── 중간보스: 개발자 (1번째 등장 기준, k = 등장 차수) ──
BOSS_HP_PER_ORDER = 500          # HP = 500 × k
BOSS_SCALE_PER_ORDER = 0.15      # 피해(접촉·탄)·탄속 × (1 + 0.15 × (k − 1))
BOSS_SPEED = 60.0
BOSS_RADIUS = 28
BOSS_CONTACT_DAMAGE = 15
BOSS_BULLET_DAMAGE = 8
BOSS_BULLET_SPEED = 250.0
BOSS_BULLET_RADIUS = 6
BOSS_BULLET_LIFETIME = 4.0
BOSS_BULLET_CAP = 60             # 화면에 동시에 있는 보스 탄 상한
HOTFIX_PERIOD = 3.0              # 핫픽스 투척: 플레이어를 향해 부채꼴 3발
HOTFIX_COUNT = 3
HOTFIX_SPREAD_DEG = 15.0
COFFEE_PERIOD = 5.0              # 커피 탄막: 원형
COFFEE_BASE = 12                 # min(12 + 4 × (k − 1), 24)
COFFEE_STEP = 4
COFFEE_MAX = 24
BOSS_INTRO_TIME = 1.0            # 등장 전 화면 흔들림(초)
BOSS_COOLDOWN_TIME = 120.0       # 재정비(GDD v2.13): 중간보스 처치 뒤 이 시간 동안 LOAD 100% 판정으로는 등장하지 않음. 첫 보스에는 없음
BOSS_COOLDOWN_TEXT = "재정비 중"
BOSS_FORCE_TIME = 180.0          # 안전장치(GDD v2.10): 시작·마지막 중간보스 처치 뒤 이만큼 지나도 LOAD 판정이 안 되면 강제 등장
BOSS_FORCE_WARN_TIME = 3.0       # 강제 등장 전 경고 문구 시간(초). 경고가 끝나면 보통 등장 연출(흔들림)
BOSS_FORCE_WARN_TEXT = "경고: 개발자가 직접 나섭니다!"
FINAL_BOSS_TIME = 900.0          # 15:00 최종보스(M5 구현). 지금은 이 시각 이후 강제 등장을 막는 데만 쓴다
BOSS_SHAKE_AMPLITUDE = 6.0       # px, 그림에만 적용
BOSS_SPAWN_MARGIN = 60           # 플레이어 화면 위쪽 바깥 거리
BOSS_HACK_SLOW_FACTOR = 0.5      # 보스에게는 해킹 감속이 절반만
BOSS_LEVELUPS = 3                # 처치 보상: 증강 선택 창 3번
BOSS_SPRITE_SCALE = 3            # 20×20 도트 → 60 px
BOSS_BOB = 2                     # 위아래 흔들림(px)
PIXEL_SCALE = 3                  # 도트 1칸 = 3 px (ART.md 픽셀 표현 규칙, 일반 플레이 그림 전용)
PLAYER_WALK_FRAME = 0.2          # 걷기 WALK1/WALK2 번갈아(초)
PLAYER_BLINK_EVERY = 2.0         # 대기 중 깜빡임 주기(초)
PLAYER_BLINK_TIME = 0.15         # 깜빡임 길이(초)
PLAYER_MOVING_HOLD = 0.05        # 마지막 이동 뒤 이 시간까지 걷는 그림(그리기가 스텝보다 잦을 때 끊김 방지)
PICKUP_SPARKLE_EVERY = 1.6        # 데이터 조각 반짝임 주기(초), 조각마다 위치로 엇갈림
PICKUP_SPARKLE_TIME = 0.2         # 반짝임 길이(초)
COLOR_HACK_ZONE = (155, 123, 255)  # #9B7BFF 해킹 범위(일반 플레이, ART.md 제어 스킬 색). --bench는 COLOR_HACK 원 그대로
HACK_ZONE_FILL_ALPHA = 40          # 반투명 채움 알파(0~255)
HACK_ZONE_DASHES = 20              # 점선 칸 수(칠한 칸 + 빈 칸 한 쌍이 1)
HACK_ZONE_TURN = 0.08              # 점선 회전 속도(바퀴/초)
ENEMY_ANIM_FRAME = 0.15          # 슬라임 출렁임 프레임 시간(초, handoff-01)
COLOR_BOSS_BORDER = (255, 59, 92)
COLOR_BOSS_BULLET = (255, 110, 70)

# ── 벤치마크 ─────────────────────────────────────────
BENCH_STAGES = (100, 500, 1000, 2000, 5000)  # 단계별 유지할 적 수
BENCH_WARMUP_FRAMES = 120    # 단계마다 버리는 프레임
BENCH_MEASURE_FRAMES = 600   # 단계마다 측정하는 프레임
BENCH_ORBIT_RADIUS = 50.0    # 플레이어가 도는 원의 반지름(원점 중심)
BENCH_SEED = 42
BENCH_RESULTS_DIR = "bench/results"

# ── 디버그 ───────────────────────────────────────────
DEBUG_AVG_FRAMES = 60        # F3 표시의 FPS·프레임 시간 평균 구간

# ── 색 ───────────────────────────────────────────────
COLOR_BG = (14, 16, 22)
COLOR_GRID = (28, 32, 42)
GRID_SIZE = 64
COLOR_PLAYER = (80, 230, 120)
COLOR_PLAYER_HURT = (230, 255, 230)
COLOR_PROJECTILE = (160, 255, 170)
COLOR_SLIME = (255, 140, 50)
COLOR_HP_BAR = (220, 60, 60)
COLOR_HP_BAR_BG = (50, 20, 20)
COLOR_LOAD_BAR_BG = (40, 30, 34)
COLOR_TEXT = (230, 230, 230)
COLOR_TEXT_DIM = (150, 155, 165)
COLOR_PICKUP = (90, 190, 255)
COLOR_XP_BAR = (191, 248, 255)     # #BFF8FF 경험치 바 (GDD v2.9, 데이터 조각과 같은 계열)
COLOR_XP_BAR_BG = (22, 44, 52)
COLOR_XP_TEXT_ON_BAR = (14, 16, 24)  # 채워진 바 위 글자(#0E1018)
COLOR_SKILL_TEXT = (140, 240, 160)
COLOR_PASSIVE_TEXT = (160, 200, 255)
COLOR_CONSUMABLE_TEXT = (255, 230, 140)
COLOR_CARD_BG = (30, 34, 46)
COLOR_CARD_BORDER = (90, 100, 120)
COLOR_CARD_HOVER = (140, 240, 160)
