"""도트 데이터 검사(handoff-01 7절 제안): 프레임 크기·줄 길이가 같고 PALETTE 밖 글자가 없다."""
from assets import sprites
from ui.pixel_sprites import check_frames


def test_player_frames():
    assert check_frames([sprites.IDLE, sprites.BLINK, sprites.WALK1, sprites.WALK2], sprites.PALETTE) == (16, 16)


def test_boss_frame():
    assert check_frames([sprites.DEV], sprites.PALETTE) == (20, 20)


def test_enemy_frames():
    from assets import sprites_enemies as se
    assert check_frames(se.SLIME_ANIM, se.PALETTE) == (12, 12)
    assert check_frames(se.LEAK_ANIM, se.PALETTE) == (14, 14)
    assert check_frames(se.LEAK_SMALL_ANIM, se.PALETTE) == (8, 8)
    assert check_frames(se.WORM_ANIM, se.PALETTE) == (16, 10)


def test_pickup_frames():
    from assets import sprites_pickups as sp
    assert check_frames(sp.FRAGMENT_ANIM, sp.PALETTE) == (7, 7)
