"""증강 선택지 규칙 (GDD "선택지 규칙" 1·3·4·5). 일회용(규칙 2)은 M3에서 추가."""
import random

from passives.base import Passive
from skills.base import Skill
from systems.augment import (AddPassive, AddSkill, LevelUpPassive, LevelUpSkill,
                             RecoverHP, roll_choices)


def _skill_types(n):
    return tuple(type(f"S{i}", (Skill,), {"name": f"S{i}"}) for i in range(n))


def _passive_types(n):
    return tuple(type(f"P{i}", (Passive,), {"name": f"P{i}"}) for i in range(n))


def _target(aug):
    for attr in ("skill_type", "passive_type"):
        if hasattr(aug, attr):
            return getattr(aug, attr)
    for attr in ("skill", "passive"):
        if hasattr(aug, attr):
            return type(getattr(aug, attr))
    return None


def test_three_unique_choices():
    st, pt = _skill_types(4), _passive_types(5)
    skills = [st[0]()]
    for seed in range(200):
        ch = roll_choices(random.Random(seed), skills, [], st, pt)
        assert len(ch) == 3
        targets = [_target(a) for a in ch]
        assert len(set(targets)) == 3  # 같은 항목은 한 번만


def test_owned_skill_appears_as_levelup_not_add():
    st, pt = _skill_types(2), ()
    skills = [st[0]()]
    ch = roll_choices(random.Random(1), skills, [], st, pt)
    kinds = {type(a) for a in ch}
    assert kinds == {LevelUpSkill, AddSkill}
    assert len(ch) == 2  # 후보가 2개뿐이면 2개만


def test_maxed_excluded():
    st, pt = _skill_types(1), _passive_types(1)
    s = st[0](level=5)
    p = pt[0](level=3)
    ch = roll_choices(random.Random(0), [s], [p], st, pt)
    assert len(ch) == 1 and isinstance(ch[0], LevelUpPassive)


def test_slot_limit_blocks_new_skills():
    st, pt = _skill_types(8), ()
    owned = [t(level=5) for t in st[:5]] + [st[5](level=2)]  # 6칸 가득
    for seed in range(50):
        ch = roll_choices(random.Random(seed), owned, [], st, pt)
        assert all(not isinstance(a, AddSkill) for a in ch)
        assert len(ch) == 1 and isinstance(ch[0], LevelUpSkill)


def test_falls_back_to_other_kind():
    st, pt = _skill_types(1), _passive_types(5)
    s = st[0](level=5)  # 스킬 후보 없음 → 모두 패시브에서
    for seed in range(50):
        ch = roll_choices(random.Random(seed), [s], [], st, pt)
        assert len(ch) == 3 and all(isinstance(a, AddPassive) for a in ch)


def test_both_kinds_appear_over_many_rolls():
    st, pt = _skill_types(4), _passive_types(5)
    seen = set()
    for seed in range(100):
        for a in roll_choices(random.Random(seed), [st[0]()], [], st, pt):
            seen.add(type(a))
    assert {LevelUpSkill, AddSkill, AddPassive} <= seen


def test_all_maxed_gives_recover_hp():
    st, pt = _skill_types(4), _passive_types(5)
    skills = [t(level=5) for t in st]
    passives = [t(level=5) for t in pt]
    ch = roll_choices(random.Random(0), skills, passives, st, pt)
    assert len(ch) == 1 and isinstance(ch[0], RecoverHP)


def test_same_rng_same_choices():
    st, pt = _skill_types(4), _passive_types(5)
    skills = [st[0]()]
    a = roll_choices(random.Random(7), skills, [], st, pt)
    b = roll_choices(random.Random(7), skills, [], st, pt)
    assert [(type(x), _target(x)) for x in a] == [(type(x), _target(x)) for x in b]


def test_passive_effects_stack_as_specified():
    """오버클럭만 곱셈, 나머지는 합산. 메모리 증설은 얻는 즉시 그만큼 회복."""
    from entities.player import Player
    from passives import PASSIVE_TYPES

    p = Player()
    p.hp = 50
    passives = [t() for t in PASSIVE_TYPES]
    p.apply_passives(passives)
    assert (p.hp, p.max_hp) == (70, 120)
    for q in passives:
        q.level = 5
    p.apply_passives(passives)
    assert (p.hp, p.max_hp) == (150, 200)
    assert abs(p.cooldown_mult - 0.92 ** 5) < 1e-12
    assert abs(p.damage_mult - 1.5) < 1e-12
    assert abs(p.speed - 280.0) < 1e-9
    assert abs(p.absorb_radius - 180.0) < 1e-9


# ── 일회용 (규칙 2, M3) ─────────────────────────────────
import config  # noqa: E402
from core.scene import PlayScene  # noqa: E402
from engine import load_engine  # noqa: E402
from systems.augment import CONSUMABLE_TYPES, BackupRestore, Consumable, Format  # noqa: E402


def _consumables(choices):
    return [a for a in choices if isinstance(a, Consumable)]


def test_consumable_at_most_one_and_about_15_percent():
    st, pt = _skill_types(4), _passive_types(5)
    hits = 0
    rolls = 2000
    for seed in range(rolls):
        ch = roll_choices(random.Random(seed), [st[0]()], [], st, pt, consumable_types=CONSUMABLE_TYPES)
        assert len(ch) == 3
        c = _consumables(ch)
        assert len(c) <= 1
        hits += len(c)
    assert 0.12 < hits / rolls < 0.18


def test_no_consumable_when_slot_full():
    st, pt = _skill_types(4), _passive_types(5)
    for seed in range(300):
        ch = roll_choices(random.Random(seed), [st[0]()], [], st, pt, consumable_types=())
        assert not _consumables(ch)


def test_both_consumables_appear():
    st, pt = _skill_types(4), _passive_types(5)
    seen = set()
    for seed in range(500):
        for a in roll_choices(random.Random(seed), [], [], st, pt, consumable_types=CONSUMABLE_TYPES):
            seen.add(type(a))
    assert {Format, BackupRestore} <= seen


def test_same_seed_same_consumable_rolls():
    st, pt = _skill_types(4), _passive_types(5)
    a = [type(x) for x in roll_choices(random.Random(7), [], [], st, pt, consumable_types=CONSUMABLE_TYPES)]
    b = [type(x) for x in roll_choices(random.Random(7), [], [], st, pt, consumable_types=CONSUMABLE_TYPES)]
    assert a == b


def _scene():
    return PlayScene(load_engine("v1"), 1)


def test_consumable_goes_to_slot_and_space_uses_it():
    scene = _scene()
    scene.player.hp = 10
    BackupRestore().apply(scene)
    assert isinstance(scene.consumable, BackupRestore)
    scene.use_consumable()
    assert scene.consumable is None and scene.player.hp == 60  # 최대 HP 100의 50%
    scene.use_consumable()  # 빈 칸이면 아무 일도 없다
    assert scene.player.hp == 60


def test_backup_restore_capped_at_max():
    scene = _scene()
    scene.player.hp = 90
    BackupRestore().use(scene)
    assert scene.player.hp == scene.player.max_hp


def test_format_kills_on_screen_enemies_and_drops_xp():
    scene = _scene()
    scene.enemies.spawn(0, 100.0, 100.0)     # 화면 안
    scene.enemies.spawn(0, -600.0, 300.0)    # 화면 안(가장자리 근처)
    scene.enemies.spawn(0, 900.0, 0.0)       # 화면 밖
    Format().use(scene)
    assert scene.enemies.count == 1 and scene.enemies.x[0] == 900.0
    assert scene.kills == 2 and scene.pickups.count == 2


def test_format_hits_boss_for_10_percent_without_compute_bonus():
    scene = _scene()
    scene.player.damage_mult = 1.5  # 연산 강화가 있어도
    scene.developer.begin(scene)
    for _ in range(60):
        scene.step(config.SIM_DT)
    boss = scene.boss
    boss.hp = boss.max_hp
    Format().use(scene)
    assert boss.hp == boss.max_hp - 50


def test_format_can_kill_boss():
    scene = _scene()
    scene.developer.begin(scene)
    for _ in range(60):
        scene.step(config.SIM_DT)
    scene.boss.hp = 10
    Format().use(scene)
    scene.step(config.SIM_DT)
    assert scene.boss is None and scene.load.cap == 600
