import config


class Camera:
    """플레이어를 화면 가운데에 두고 따라간다."""

    def __init__(self, w=config.SCREEN_W, h=config.SCREEN_H):
        self.w = w
        self.h = h
        self.x = 0.0  # 화면 중심의 월드 좌표
        self.y = 0.0

    def follow(self, x, y):
        self.x = x
        self.y = y

    @property
    def offset(self):
        """월드 좌표에 더하면 화면 좌표가 되는 값."""
        return self.w / 2 - self.x, self.h / 2 - self.y

    def to_screen(self, x, y):
        ox, oy = self.offset
        return x + ox, y + oy
