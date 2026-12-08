# sprites_enemies.py: 적 3종 도트 (handoff-01). 형식은 assets/sprites.py와 같다.
# 글자 하나 = 픽셀 하나, "." = 투명. 화면 배율 3 (도트 1칸 = 3 px).
# 충돌 판정은 GDD의 원 그대로다. 그림 크기와 충돌 반경은 서로 관계없다.

PALETTE = {
    "K": "#0B0D14",  # 외곽선, 눈동자 (sprites.py와 같은 값)
    "W": "#EDEFF5",  # 눈 흰자 (sprites.py와 같은 값)
    # 글리치 슬라임
    "O": "#FF8A3D",  # 몸 (ART.md 슬라임)
    "o": "#C4581F",  # 몸 그림자
    "Y": "#FFC07A",  # 몸 하이라이트
    # 메모리 누수
    "R": "#E8553A",  # 몸, 물방울 (ART.md 메모리 누수, sprites.py R과 같은 값)
    "r": "#A3311E",  # 몸 그림자
    "L": "#FF8E70",  # 몸 하이라이트
    # 무한루프 웜
    "M": "#F2B13B",  # 몸 (ART.md 무한루프 웜, sprites.py M과 같은 값)
    "m": "#B47A1A",  # 몸 그림자
    "N": "#FFE39A",  # 몸 하이라이트
}

# ---------------------------------------------------------------
# 글리치 슬라임 12x12 (화면 36x36 px). 바닥 줄(11행)과 가로 가운데(5|6열 사이),
# 눈 위치(7~8행, 3~4열·7~8열)는 모든 프레임에서 같다. 몸만 눌리고 늘어난다.
# 재생 순서: SLIME_REST → SLIME_SQUASH → SLIME_REST → SLIME_STRETCH, 0.15초씩, 반복
# ---------------------------------------------------------------
SLIME_REST = [
    "............",
    "............",
    "............",
    "....KKKK....",
    "..KKYYOOKK..",
    ".KYYOOOOOOK.",
    ".KYOOOOOOOK.",
    ".KOWKOOWKOK.",
    ".KOKKOOKKOK.",
    ".KOOOOOOOOK.",
    ".KoOOOOOOoK.",
    "..KKKKKKKK..",
]

SLIME_SQUASH = [
    "............",
    "............",
    "............",
    "............",
    "...KKKKKK...",
    ".KKYYOOOOKK.",
    "KYYOOOOOOOOK",
    "KOOWKOOWKOOK",
    "KOOKKOOKKOOK",
    "KOOOOOOOOOOK",
    "KooOOOOOOooK",
    ".KKKKKKKKKK.",
]

SLIME_STRETCH = [
    "............",
    "............",
    "....KKKK....",
    "...KYYOOK...",
    "..KYYOOOOK..",
    ".KYOOOOOOOK.",
    ".KOOOOOOOOK.",
    ".KOWKOOWKOK.",
    ".KOKKOOKKOK.",
    "..KOOOOOOK..",
    "..KoOOOOoK..",
    "...KKKKKK...",
]

SLIME_ANIM = [SLIME_REST, SLIME_SQUASH, SLIME_REST, SLIME_STRETCH]

# ---------------------------------------------------------------
# 메모리 누수 14x14 (화면 42x42 px). 몸(0~10행)은 네 프레임이 똑같다.
# 바뀌는 곳은 물방울뿐이다: LEAK_1·LEAK_2는 바닥 외곽선(11행) 9열이 K → R(물방울이 맺힘)이고
# 12~13행 8~10열에 물방울이 늘어지며, LEAK_3은 11행이 LEAK_0과 같고 13행에 떨어진 물방울만 있다.
# 재생 순서: LEAK_0 → LEAK_1 → LEAK_2 → LEAK_3, 0.2초씩, 반복
# ---------------------------------------------------------------
LEAK_0 = [
    "..............",
    "...KKKKKKKK...",
    "..KLLRRRRRRK..",
    ".KLLRRRRRRRRK.",
    ".KLRRRRRRRRRK.",
    ".KRRWKRRWKRRK.",
    ".KRRKKRRKKRRK.",
    ".KRRRRRRRRRRK.",
    ".KrRRKKKKRRrK.",
    ".KrrRRRRRRrrK.",
    "..KrrrrrrrrK..",
    "...KKKKKKKK...",
    "..............",
    "..............",
]

LEAK_1 = [
    "..............",
    "...KKKKKKKK...",
    "..KLLRRRRRRK..",
    ".KLLRRRRRRRRK.",
    ".KLRRRRRRRRRK.",
    ".KRRWKRRWKRRK.",
    ".KRRKKRRKKRRK.",
    ".KRRRRRRRRRRK.",
    ".KrRRKKKKRRrK.",
    ".KrrRRRRRRrrK.",
    "..KrrrrrrrrK..",
    "...KKKKKKRK...",
    "........KRK...",
    ".........K....",
]

LEAK_2 = [
    "..............",
    "...KKKKKKKK...",
    "..KLLRRRRRRK..",
    ".KLLRRRRRRRRK.",
    ".KLRRRRRRRRRK.",
    ".KRRWKRRWKRRK.",
    ".KRRKKRRKKRRK.",
    ".KRRRRRRRRRRK.",
    ".KrRRKKKKRRrK.",
    ".KrrRRRRRRrrK.",
    "..KrrrrrrrrK..",
    "...KKKKKKRK...",
    "........KRK...",
    "........KRK...",
]

LEAK_3 = [
    "..............",
    "...KKKKKKKK...",
    "..KLLRRRRRRK..",
    ".KLLRRRRRRRRK.",
    ".KLRRRRRRRRRK.",
    ".KRRWKRRWKRRK.",
    ".KRRKKRRKKRRK.",
    ".KRRRRRRRRRRK.",
    ".KrRRKKKKRRrK.",
    ".KrrRRRRRRrrK.",
    "..KrrrrrrrrK..",
    "...KKKKKKKK...",
    "..............",
    "........KRK...",
]

LEAK_ANIM = [LEAK_0, LEAK_1, LEAK_2, LEAK_3]

# ---------------------------------------------------------------
# 작은 누수 8x8 (화면 24x24 px, 분열체 HP 8). 바닥 줄(7행)과 눈(4행 2·5열)은 같다.
# 재생 순서: LEAK_SMALL_0 → LEAK_SMALL_1, 0.2초씩, 반복
# ---------------------------------------------------------------
LEAK_SMALL_0 = [
    "........",
    "..KKKK..",
    ".KLLRRK.",
    "KLRRRRRK",
    "KRKRRKRK",
    "KrRRRRrK",
    ".KrrrrK.",
    "..KKKK..",
]

LEAK_SMALL_1 = [
    "........",
    "........",
    ".KKKKKK.",
    "KLLRRRRK",
    "KRKRRKRK",
    "KrRRRRrK",
    "KrrrrrrK",
    ".KKKKKK.",
]

LEAK_SMALL_ANIM = [LEAK_SMALL_0, LEAK_SMALL_1]

# ---------------------------------------------------------------
# 무한루프 웜 16x10 (화면 48x30 px). 머리(9~15열)는 네 프레임이 똑같고,
# 뒤의 마디 3개가 시간차를 두고 위아래로 1칸씩 출렁인다. 기본 방향은 오른쪽.
# 재생 순서: WORM_0 → WORM_1 → WORM_2 → WORM_3, 0.1초씩, 반복
# ---------------------------------------------------------------
WORM_0 = [
    "................",
    "....KKKKKKKKKK..",
    "...KMMKMMKMNMMK.",
    "..KMMKMMKMNMWWMK",
    ".KKMMKMMKMMMWKMK",
    "KMKMMKMMKMMMMMMK",
    "KMMKmmKmKMMMMKMK",
    ".KmmKKKKKKmmmmK.",
    "..KK......KKKK..",
    "................",
]

WORM_1 = [
    "....KKK.........",
    "...KMMMKKKKKKK..",
    "..KMMMKMMKMNMMK.",
    ".KKMMKMMKMNMWWMK",
    "KMKMMKMMKMMMWKMK",
    "KMMKmKMMKMMMMMMK",
    ".KmmKKKmKMMMMKMK",
    "..KK...KKKmmmmK.",
    "..........KKKK..",
    "................",
]

WORM_2 = [
    "................",
    "..KKKKKKKKKKKK..",
    ".KMKMMKMMKMNMMK.",
    "KMKMMKMMKMNMWWMK",
    "KMKMMKMMKMMMWKMK",
    ".KKMMKMMKMMMMMMK",
    "..KKmmKmKMMMMKMK",
    "....KKKKKKmmmmK.",
    "..........KKKK..",
    "................",
]

WORM_3 = [
    "................",
    ".......KKKKKKK..",
    "..KKKKKMMKMNMMK.",
    ".KMKMKMMKMNMWWMK",
    "KMKMMKMMKMMMWKMK",
    "KMKMMKMMKMMMMMMK",
    ".KKMMMKmKMMMMKMK",
    "..KKmmmKKKmmmmK.",
    "....KKK...KKKK..",
    "................",
]

WORM_ANIM = [WORM_0, WORM_1, WORM_2, WORM_3]

# 그리기 규칙 (handoff-01 4)·5) 참고)
# - 모든 적: 화면 배율 3, 개체 위치(충돌 원 중심)에 그림 가운데를 맞춘다.
# - 좌우 방향: 플레이어보다 오른쪽에 있으면(왼쪽으로 다가가면) 좌우 반전(pygame.transform.flip).
# - 같은 종류가 박자를 맞춰 움직이지 않도록 시작 프레임을 uid로 엇갈리게 한다(uid % 프레임 수).
# - 피격 0.08초: "." 과 "K" 를 뺀 모든 칸을 #FFFFFF로 바꾼 흰색 판을 미리 만들어 둔다.
