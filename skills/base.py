class Skill:
    """자동 발동 스킬. Lv1~Lv5."""

    key = "skill"
    name = "스킬"
    max_level = 5
    # level_desc[0]은 Lv1 기본 효과, level_desc[n]은 Lv(n+1)에서 바뀌는 점
    level_desc = ("",) * 5

    def __init__(self, level=1):
        self.level = level
        self.timer = 0.0  # 다음 발동까지 남은 시간(초)

    def level_up(self):
        self.level = min(self.level + 1, self.max_level)

    def update(self, dt, scene):
        raise NotImplementedError
