"""도트 그리기 기반 (ART.md "픽셀 표현 규칙", GDD v2.9).

- 도트 데이터(글자 하나 = 칸 하나, "." = 투명)는 원본 격자 그대로 두고, 시작할 때 한 번만 배율 3으로 확대해 캐시한다.
- 확대는 pygame.transform.scale만 쓴다(smoothscale 금지). 회전하지 않고 방향은 좌우 반전만 쓴다.
- 프레임마다 (보통·좌우 반전) × (보통·흰색 판) 4장을 미리 만든다. 흰색 판은 "."과 "K"를 뺀 칸을 흰색으로 칠한다
  (외곽선 K는 남겨 모양이 보이게, handoff-01 5절).
- 화면 위치는 3px 단위로 반올림한다(snap). 게임 좌표와 충돌 판정은 건드리지 않는다.

렌더러 공통 코드라 engine/ 밖에 둔다. 일반 플레이 그림에만 쓰고 --bench에서는 쓰지 않는다.
"""
import pygame

import config

WHITE = "#FFFFFF"
KEEP_IN_WHITE = (".", "K")  # 흰색 판에서도 그대로 두는 글자


def check_frames(frames, palette):
    """프레임 크기가 모두 같고, 줄 길이가 같고, PALETTE에 없는 글자가 없는지. (가로, 세로)를 돌려준다."""
    h = len(frames[0])
    w = len(frames[0][0])
    for rows in frames:
        if len(rows) != h:
            raise ValueError(f"프레임 높이가 다르다: {len(rows)} != {h}")
        for row in rows:
            if len(row) != w:
                raise ValueError(f"줄 길이가 다르다: {row!r}")
            for ch in row:
                if ch != "." and ch not in palette:
                    raise ValueError(f"PALETTE에 없는 글자: {ch!r}")
    return w, h


def rows_surface(rows, palette, scale=config.PIXEL_SCALE, white=False):
    """도트 한 장 → 배율 scale Surface. white면 "."·"K" 밖 칸을 흰색으로."""
    h, w = len(rows), len(rows[0])
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            color = WHITE if white and ch not in KEEP_IN_WHITE else palette[ch]
            surf.set_at((x, y), pygame.Color(color))
    return pygame.transform.scale(surf, (w * scale, h * scale))


class PixelAnim:
    """프레임 목록 하나의 캐시. get(i, flip, white)로 미리 만든 Surface를 꺼낸다."""

    def __init__(self, frames, palette, scale=config.PIXEL_SCALE):
        self.w, self.h = check_frames(frames, palette)
        self.scale = scale
        self.count = len(frames)
        self._surfs = {}
        for white in (False, True):
            plain = [rows_surface(rows, palette, scale, white) for rows in frames]
            self._surfs[(False, white)] = plain
            self._surfs[(True, white)] = [pygame.transform.flip(s, True, False) for s in plain]

    @property
    def size(self):
        return self.w * self.scale, self.h * self.scale

    def get(self, i, flip=False, white=False):
        return self._surfs[(flip, white)][i % self.count]


def snap(v, step=config.PIXEL_SCALE):
    """화면 좌표를 3px 단위로 반올림."""
    return int(round(v / step)) * step


def blit_center(screen, surf, x, y):
    """그림 가운데를 (x, y)에 맞춰 그린다. 왼쪽 위 모서리를 3px 단위로 반올림해 도트 격자에 맞춘다
    (가로·세로가 짝수 칸이면 가운데를 반올림한 것과 같다)."""
    w, h = surf.get_size()
    screen.blit(surf, (snap(x - w / 2), snap(y - h / 2)))
