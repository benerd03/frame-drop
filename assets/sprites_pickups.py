# sprites_pickups.py: 데이터 조각 도트 (GDD v2.9, ART.md "경험치 조각: #BFF8FF 작은 마름모, 반짝임").
# 형식은 assets/sprites.py와 같다. 화면 배율 3 (7×7 → 21 px, 몸 마름모는 5칸 = 15 px). 흡수·먹기 판정은 원 r5 그대로.
PALETTE = {
    "C": "#BFF8FF",  # 몸 (ART.md 경험치 조각)
    "c": "#6FC6DA",  # 그림자
    "W": "#FFFFFF",  # 반짝임
}

FRAGMENT = [
    ".......",
    "...C...",
    "..CWC..",
    ".CCCCc.",
    "..cCc..",
    "...c...",
    ".......",
]

FRAGMENT_SPARKLE = [
    "...W...",
    "...C...",
    "..CWC..",
    "WCCWCcW",
    "..cCc..",
    "...c...",
    "...W...",
]

FRAGMENT_ANIM = [FRAGMENT, FRAGMENT_SPARKLE]
