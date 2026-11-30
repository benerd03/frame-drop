"""경험치 공식: Lv n → n+1 = 5n, 연속 레벨업."""
from systems.experience import Experience, xp_to_next


def test_formula():
    assert [xp_to_next(n) for n in range(1, 6)] == [5, 10, 15, 20, 25]


def test_single_levelup_and_carry():
    e = Experience()
    assert e.add(4) == 0 and e.level == 1
    assert e.add(3) == 1  # 7 = 5 + 2
    assert (e.level, e.xp) == (2, 2)


def test_multiple_levelups_at_once():
    e = Experience()
    # 5 + 10 + 15 = 30 → Lv4, 1 남음
    assert e.add(31) == 3
    assert (e.level, e.xp) == (4, 1)
