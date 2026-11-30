class Passive:
    """패시브 증강. 스킬 6칸과 별도로 보유하며 최대 Lv5. 효과는 플레이어 능력치 배율로 반영된다."""

    key = "passive"
    name = "패시브"
    max_level = 5
    desc = ""  # 레벨당 효과 설명

    def __init__(self, level=1):
        self.level = level

    def level_up(self):
        self.level = min(self.level + 1, self.max_level)
