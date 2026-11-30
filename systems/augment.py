"""증강(레벨업 선택지)과 선택지 뽑기 규칙 (GDD "선택지 규칙").

M2에서는 규칙 1·3·4·5를 구현한다. 규칙 2(일회용)는 M3에서 추가한다.
"""
import config


class Augment:
    category = ""  # 카드 위쪽에 보이는 종류 글자

    @property
    def title(self):
        raise NotImplementedError

    @property
    def description(self):
        return ""

    def apply(self, scene):
        raise NotImplementedError


class AddSkill(Augment):
    category = "새 스킬"

    def __init__(self, skill_type):
        self.skill_type = skill_type

    @property
    def title(self):
        return f"{self.skill_type.name} Lv1"

    @property
    def description(self):
        return self.skill_type.level_desc[0]

    def apply(self, scene):
        scene.skills.append(self.skill_type())


class LevelUpSkill(Augment):
    category = "스킬 강화"

    def __init__(self, skill):
        self.skill = skill

    @property
    def title(self):
        return f"{self.skill.name} Lv{self.skill.level + 1}"

    @property
    def description(self):
        return self.skill.level_desc[self.skill.level]

    def apply(self, scene):
        self.skill.level_up()


class AddPassive(Augment):
    category = "새 패시브"

    def __init__(self, passive_type):
        self.passive_type = passive_type

    @property
    def title(self):
        return f"{self.passive_type.name} Lv1"

    @property
    def description(self):
        return self.passive_type.desc

    def apply(self, scene):
        scene.passives.append(self.passive_type())
        scene.on_passives_changed()


class LevelUpPassive(Augment):
    category = "패시브 강화"

    def __init__(self, passive):
        self.passive = passive

    @property
    def title(self):
        return f"{self.passive.name} Lv{self.passive.level + 1}"

    @property
    def description(self):
        return self.passive.desc

    def apply(self, scene):
        self.passive.level_up()
        scene.on_passives_changed()


class RecoverHP(Augment):
    """보유한 스킬·패시브가 모두 만레벨이고 새로 얻을 것도 없을 때 나오는 선택지."""

    category = "회복"

    @property
    def title(self):
        return f"HP {config.RECOVER_HP_AMOUNT} 회복"

    @property
    def description(self):
        return "최대 HP를 넘지 않음"

    def apply(self, scene):
        scene.player.heal(config.RECOVER_HP_AMOUNT)


def skill_candidates(skills, skill_types, max_slots=config.MAX_SKILL_SLOTS):
    owned = {type(s) for s in skills}
    cands = [LevelUpSkill(s) for s in skills if s.level < s.max_level]
    if len(skills) < max_slots:
        cands += [AddSkill(t) for t in skill_types if t not in owned]
    return cands


def passive_candidates(passives, passive_types):
    owned = {type(p) for p in passives}
    cands = [LevelUpPassive(p) for p in passives if p.level < p.max_level]
    cands += [AddPassive(t) for t in passive_types if t not in owned]
    return cands


def roll_choices(rng, skills, passives, skill_types, passive_types,
                 n=config.AUGMENT_CHOICES, max_slots=config.MAX_SKILL_SLOTS):
    """선택지 최대 n개를 뽑는다.

    칸마다 스킬/패시브를 50:50으로 정하고 그 종류의 남은 후보에서 무작위로 뽑는다.
    정한 종류에 후보가 없으면 다른 종류에서 뽑고, 둘 다 없으면 그만큼만 돌려준다.
    후보가 하나도 없으면 [RecoverHP()].
    """
    skill_c = skill_candidates(skills, skill_types, max_slots)
    passive_c = passive_candidates(passives, passive_types)
    if not skill_c and not passive_c:
        return [RecoverHP()]

    choices = []
    for _ in range(n):
        if not skill_c and not passive_c:
            break
        first, second = (skill_c, passive_c) if rng.random() < 0.5 else (passive_c, skill_c)
        pool = first if first else second
        choices.append(pool.pop(rng.randrange(len(pool))))
    return choices
