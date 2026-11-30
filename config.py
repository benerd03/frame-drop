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

# ── 적: 글리치 슬라임 ────────────────────────────────
SLIME_HP = 10
SLIME_SPEED = 70.0
SLIME_RADIUS = 10
SLIME_CONTACT_DAMAGE = 5

# ── 스폰 ─────────────────────────────────────────────
SPAWN_RATE_START = 2.0       # 초당 마리
SPAWN_RATE_STEP = 1.0        # 증가량(초당 마리)
SPAWN_RATE_INTERVAL = 30.0   # 증가 주기(초)
SPAWN_MARGIN_MIN = 50        # 화면 가장자리 바깥 띠(px)
SPAWN_MARGIN_MAX = 100
RELOCATE_DISTANCE = 1500.0   # 이 거리 이상 멀어지면 점대칭 위치로 재배치

# ── 스킬: 패킷 샷 Lv1 ────────────────────────────────
PACKET_COOLDOWN = 1.0
PACKET_DAMAGE = 10
PACKET_SPEED = 500.0
PACKET_LIFETIME = 1.5
PACKET_RANGE = PACKET_SPEED * PACKET_LIFETIME   # 750 px
PROJECTILE_RADIUS = 4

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
COLOR_TEXT = (230, 230, 230)
