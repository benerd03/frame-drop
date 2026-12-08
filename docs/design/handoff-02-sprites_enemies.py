# handoff-02: 레거시 코드·스캐너 봇 도트, 무한루프 웜 "마디 1칸 띄움" 비교안.
# 형식은 assets/sprites.py, handoff-01-sprites_enemies.py와 같다.
# 글자 하나 = 픽셀 하나, "." = 투명. 화면 배율 3 (도트 1칸 = 3 px).
# 이 파일의 PALETTE는 handoff-01 PALETTE와 글자가 겹치지 않는다(K·W·M·m·N은 같은 값).
# 그래서 assets/sprites_enemies.py로 옮길 때 두 PALETTE를 그대로 합치면 된다.

PALETTE = {
    "K": "#0B0D14",  # 외곽선, 눈동자, 바이저 (handoff-01과 같은 값)
    "W": "#EDEFF5",  # 눈 흰자 (handoff-01과 같은 값)
    # 레거시 코드
    "A": "#B35A22",  # 몸 (어두운 주황)
    "a": "#7A3714",  # 몸 그림자, 발
    "E": "#D9803A",  # 몸 하이라이트 (위·왼쪽 테두리)
    "C": "#3A1A0B",  # 금, 새겨진 코드 줄
    "Q": "#FFB347",  # 금 속에서 새어 나오는 빛
    # 스캐너 봇
    "T": "#FFD447",  # 몸 (노랑)
    "t": "#B8921F",  # 몸 그림자 (오른쪽)
    "U": "#FFF0A0",  # 몸 하이라이트, 분사 불꽃
    "X": "#FF3B5C",  # 눈, 충전·발사 (ART.md 보스 테두리·적 공격 예고 색)
    "x": "#8E1E33",  # 꺼진 안테나, 눈 둘레 어두운 빨강
    "Z": "#FFD6DC",  # 충전 최고조·발사 순간의 눈 중심, 안테나
    # 무한루프 웜 (handoff-01과 같은 값)
    "M": "#F2B13B",
    "m": "#B47A1A",
    "N": "#FFE39A",
}

# ---------------------------------------------------------------
# 레거시 코드 18x18 (화면 54x54 px), 충돌 r18 (GDD).
# 몸(0~14행)은 네 프레임이 칸 하나까지 같다. 금 속 빛(Q)과 발(15~17행)만 바뀐다.
# 디딘 발 = 15~17행, 든 발 = 15~16행. 왼발 3~7열, 오른발 10~14열.
# 재생 순서: LEGACY_0 → LEGACY_1 → LEGACY_2 → LEGACY_3, 0.25초씩, 반복 (느린 쿵쿵 걸음)
# ---------------------------------------------------------------
LEGACY_0 = [
    "..KKKKKKKKKKKKKK..",
    ".KEEEEEEECEEEEEEK.",
    "KEAAAAAAACAAAAAAaK",
    "KEAAAAAACAAAAAAAaK",
    "KEAKKAAACAAAAKKAaK",
    "KEAAAKKAACAKKAAAaK",
    "KEAAKWKAACAKWKAAaK",
    "KEAAAKAAAACAKAAAaK",
    "KEAAAAAAAACAAAAAaK",
    "KEACCCAACCCCAAAAaK",
    "KEAAAAAAAAAAAACAaK",
    "KEACCACCCAAACCCAaK",
    "KEAAAAAAAAAAAAACaK",
    "KaaaaaaaaaaaaaaCaK",
    ".KKKKKKKKKKKKKKKK.",
    "...KaaaK..KaaaK...",
    "...KaaaK..KKKKK...",
    "...KKKKK..........",
]

LEGACY_1 = [
    "..KKKKKKKKKKKKKK..",
    ".KEEEEEEECEEEEEEK.",
    "KEAAAAAAACAAAAAAaK",
    "KEAAAAAACAAAAAAAaK",
    "KEAKKAAACAAAAKKAaK",
    "KEAAAKKAAQAKKAAAaK",
    "KEAAKWKAAQAKWKAAaK",
    "KEAAAKAAAACAKAAAaK",
    "KEAAAAAAAACAAAAAaK",
    "KEACCCAACCCCAAAAaK",
    "KEAAAAAAAAAAAACAaK",
    "KEACCACCCAAACCCAaK",
    "KEAAAAAAAAAAAAACaK",
    "KaaaaaaaaaaaaaaCaK",
    ".KKKKKKKKKKKKKKKK.",
    "...KaaaK..KaaaK...",
    "...KaaaK..KaaaK...",
    "...KKKKK..KKKKK...",
]

LEGACY_2 = [
    "..KKKKKKKKKKKKKK..",
    ".KEEEEEEECEEEEEEK.",
    "KEAAAAAAAQAAAAAAaK",
    "KEAAAAAAQAAAAAAAaK",
    "KEAKKAAAQAAAAKKAaK",
    "KEAAAKKAAQAKKAAAaK",
    "KEAAKWKAAQAKWKAAaK",
    "KEAAAKAAAAQAKAAAaK",
    "KEAAAAAAAAQAAAAAaK",
    "KEACCCAACCCCAAAAaK",
    "KEAAAAAAAAAAAAQAaK",
    "KEACCACCCAAACCQAaK",
    "KEAAAAAAAAAAAAAQaK",
    "KaaaaaaaaaaaaaaCaK",
    ".KKKKKKKKKKKKKKKK.",
    "...KaaaK..KaaaK...",
    "...KKKKK..KaaaK...",
    "..........KKKKK...",
]

LEGACY_3 = [
    "..KKKKKKKKKKKKKK..",
    ".KEEEEEEECEEEEEEK.",
    "KEAAAAAAACAAAAAAaK",
    "KEAAAAAACAAAAAAAaK",
    "KEAKKAAACAAAAKKAaK",
    "KEAAAKKAACAKKAAAaK",
    "KEAAKWKAAQAKWKAAaK",
    "KEAAAKAAAAQAKAAAaK",
    "KEAAAAAAAACAAAAAaK",
    "KEACCCAACCCCAAAAaK",
    "KEAAAAAAAAAAAACAaK",
    "KEACCACCCAAACCCAaK",
    "KEAAAAAAAAAAAAAQaK",
    "KaaaaaaaaaaaaaaCaK",
    ".KKKKKKKKKKKKKKKK.",
    "...KaaaK..KaaaK...",
    "...KaaaK..KaaaK...",
    "...KKKKK..KKKKK...",
]

LEGACY_ANIM = [LEGACY_0, LEGACY_1, LEGACY_2, LEGACY_3]

# ---------------------------------------------------------------
# 스캐너 봇 12x12 (화면 36x36 px). 몸 삼각형(2~9행)과 바이저(4행)는 모든 프레임이 같다.
# 바뀌는 칸: 안테나 끝(0행 5~6열), 바이저 안의 눈(4행 2~9열), 분사 불꽃(10~11행 5~6열).
# 이동: SCANNER_MOVE_0 → 1 → 2 → 3, 0.15초씩 반복 (눈이 가운데→오른쪽→가운데→왼쪽으로 훑음)
# 레이저 예고 0.6초 동안: SCANNER_CHARGE_0 ↔ SCANNER_CHARGE_1, 0.1초씩 번갈아 (6장)
# 레이저 발사 0.25초 동안: SCANNER_FIRE_0 고정
# ---------------------------------------------------------------
SCANNER_MOVE_0 = [
    "....KxxK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKKKXXKKKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....UU.....",
    ".....TT.....",
]

SCANNER_MOVE_1 = [
    "....KxxK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKKKKKXXKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....TT.....",
    "............",
]

SCANNER_MOVE_2 = [
    "....KxxK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKKKXXKKKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....UU.....",
    ".....TT.....",
]

SCANNER_MOVE_3 = [
    "....KxxK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKXXKKKKKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....TT.....",
    "............",
]

SCANNER_CHARGE_0 = [
    "....KXXK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKKxXXxKKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....UU.....",
    ".....TT.....",
]

SCANNER_CHARGE_1 = [
    "....KZZK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUKxXZZXxKtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....TT.....",
    "............",
]

SCANNER_FIRE_0 = [
    "....KZZK....",
    ".....KK.....",
    ".KKKKKKKKKK.",
    "KUUUTTTTTTtK",
    "KUXXZZZZXXtK",
    ".KTTTTTTTtK.",
    "..KTTTTTtK..",
    "...KTTTtK...",
    "....KTtK....",
    ".....KK.....",
    ".....UU.....",
    ".....TT.....",
]

SCANNER_MOVE = [SCANNER_MOVE_0, SCANNER_MOVE_1, SCANNER_MOVE_2, SCANNER_MOVE_3]
SCANNER_CHARGE = [SCANNER_CHARGE_0, SCANNER_CHARGE_1]
SCANNER_FIRE = [SCANNER_FIRE_0]
# 레이저가 나오는 점: 4행 5~6열 사이(눈 가운데) = 격자 (6, 4.5). 그림 가운데(6, 6)에서 (0, -1.5칸) = (0, -4.5 px). 좌우 반전해도 같다.

# ---------------------------------------------------------------
# 무한루프 웜 "마디 1칸 띄움" 비교안 22x10 (화면 66x30 px), 충돌 r10 (GDD).
# 기존 WORM_ANIM(16x10)과 둘 중 하나를 고른다. 머리(15~21열)는 네 프레임이 같다.
# 마디(꼬리 3칸 십자, 몸 4칸 둘, 머리 5칸)는 칠한 칸끼리 1칸(외곽선)씩 떨어져 겹치지 않는다.
# 0열은 비어 있다(가로를 짝수로 맞추기 위함). 기본 방향 오른쪽.
# 재생 순서: WORM_GAP_0 → 1 → 2 → 3, 0.1초씩, 반복
# ---------------------------------------------------------------
WORM_GAP_0 = [
    "......................",
    "......................",
    ".......KK...KK...KKK..",
    "......KMMK.KMMK.KMMMK.",
    "...K.KMNMMKMNMMKMNWWMK",
    "..KMKKMMMMKMMMMKMMWKMK",
    ".KMMMKKmmK.KmmKKMMMMMK",
    "..KmK..KK...KK..KmmKK.",
    "...K.............KKK..",
    "......................",
]

WORM_GAP_1 = [
    "......................",
    ".......KK.............",
    "......KMMK..KK...KKK..",
    "...K.KMNMMKKMMK.KMMMK.",
    "..KMKKMMMMKMNMMKMNWWMK",
    ".KMMMKKmmKKMMMMKMMWKMK",
    "..KmK..KK..KmmKKMMMMMK",
    "...K........KK..KmmKK.",
    ".................KKK..",
    "......................",
]

WORM_GAP_2 = [
    "......................",
    "......................",
    "...K...KK...KK...KKK..",
    "..KMK.KMMK.KMMK.KMMMK.",
    ".KMMMKMNMMKMNMMKMNWWMK",
    "..KmKKMMMMKMMMMKMMWKMK",
    "...K..KmmK.KmmKKMMMMMK",
    ".......KK...KK..KmmKK.",
    ".................KKK..",
    "......................",
]

WORM_GAP_3 = [
    "......................",
    "......................",
    "............KK...KKK..",
    "...K...KK..KMMK.KMMMK.",
    "..KMK.KMMKKMNMMKMNWWMK",
    ".KMMMKMNMMKMMMMKMMWKMK",
    "..KmKKMMMMKKmmKKMMMMMK",
    "...K..KmmK..KK..KmmKK.",
    ".......KK........KKK..",
    "......................",
]

WORM_GAP_ANIM = [WORM_GAP_0, WORM_GAP_1, WORM_GAP_2, WORM_GAP_3]

# 그리기 규칙은 handoff-01과 같다: 배율 3, 그림 가운데 = 충돌 원 중심, 위치 3px 반올림,
# 플레이어보다 오른쪽이면 좌우 반전, 시작 프레임 uid로 엇갈림, 피격 흰색 판("."·"K" 제외 #FFFFFF).
# 스캐너 봇은 예고·발사 중에는 uid 엇갈림 없이 상태 시작 시각부터 0번 프레임으로 재생한다.
