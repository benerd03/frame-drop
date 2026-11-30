class Skill:
    """자동 발동 스킬. 레벨업 규칙은 M2에서 추가한다."""

    name = "skill"
    max_level = 5

    def __init__(self, level=1):
        self.level = level
        self.timer = 0.0  # 다음 발동까지 남은 시간(초)

    def update(self, dt, scene):
        raise NotImplementedError
