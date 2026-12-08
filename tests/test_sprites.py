"""도트 데이터 검사(handoff-01 7절 제안): 프레임 크기·줄 길이가 같고 PALETTE 밖 글자가 없다."""
from assets import sprites
from ui.pixel_sprites import check_frames


def test_player_frames():
    assert check_frames([sprites.IDLE, sprites.BLINK, sprites.WALK1, sprites.WALK2], sprites.PALETTE) == (16, 16)


def test_boss_frame():
    assert check_frames([sprites.DEV], sprites.PALETTE) == (20, 20)
