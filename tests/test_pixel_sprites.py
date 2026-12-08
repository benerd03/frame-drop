"""GDD v2.9 도트 그리기 기반: 배율 3 캐시, 좌우 반전, 흰색 판, 3px 반올림."""
import pygame
import pytest

from ui.pixel_sprites import PixelAnim, check_frames, snap

PAL = {"K": "#000000", "A": "#FF0000", "B": "#00FF00"}
FRAMES = [
    ["KA..",
     "AB.."],
    ["..AK",
     "..BA"],
]


@pytest.fixture(scope="module", autouse=True)
def _pg():
    pygame.init()


def test_scale_3_and_size():
    anim = PixelAnim(FRAMES, PAL)
    assert anim.size == (12, 6)
    assert anim.get(0).get_size() == (12, 6)
    s = anim.get(0)
    # 칸 하나 = 3×3 같은 색, 경계 흐림 없음
    for x in range(3):
        for y in range(3):
            assert s.get_at((3 + x, y))[:3] == (255, 0, 0)
    assert s.get_at((6, 0)).a == 0  # "."는 투명


def test_flip_mirrors_horizontally():
    anim = PixelAnim(FRAMES, PAL)
    a, f = anim.get(0), anim.get(0, flip=True)
    w, h = a.get_size()
    for x in range(w):
        for y in range(h):
            assert a.get_at((x, y)) == f.get_at((w - 1 - x, y))


def test_white_plate_keeps_outline_and_transparency():
    anim = PixelAnim(FRAMES, PAL)
    s = anim.get(0, white=True)
    assert s.get_at((0, 0))[:3] == (0, 0, 0)          # K 그대로
    assert s.get_at((3, 0))[:3] == (255, 255, 255)    # A → 흰색
    assert s.get_at((3, 3))[:3] == (255, 255, 255)    # B → 흰색
    assert s.get_at((9, 0)).a == 0                    # "." 투명


def test_frame_index_wraps():
    anim = PixelAnim(FRAMES, PAL)
    assert anim.get(2) is anim.get(0)
    assert anim.get(3, flip=True, white=True) is anim.get(1, flip=True, white=True)


def test_check_frames_rejects_bad_data():
    with pytest.raises(ValueError):
        check_frames([["KA", "A"]], PAL)              # 줄 길이
    with pytest.raises(ValueError):
        check_frames([["KA"], ["KA", "KA"]], PAL)     # 프레임 크기
    with pytest.raises(ValueError):
        check_frames([["KZ"]], PAL)                   # 팔레트 밖 글자


def test_snap_to_3px():
    assert [snap(v) for v in (0, 1, 1.4, 1.6, 2, 4.4, 4.6, -1.6, 100.2)] == [0, 0, 0, 3, 3, 3, 6, -3, 99]
