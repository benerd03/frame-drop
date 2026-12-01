"""증강(레벨업 선택지)과 선택지 뽑기 규칙 (GDD "선택지 규칙" 1~5)."""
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


class Consumable(Augment):
    """일회용: 고르면 보관 칸에 들어가고, Space로 쓰면 칸이 빈다(보관 칸 1개)."""

    category = "일회용"
    name = ""
    desc = ""

    @property
    def title(self):
        return self.name

    @property
    def description(self):
        return f"{self.desc} (Space로 사용)"

    def apply(self, scene):
        scene.consumable = self

    def use(self, scene):
        raise NotImplementedError


class Format(Consumable):
    name = "포맷"
    desc = "화면 안의 일반 적을 전부 처치(경험치는 떨어뜨림). 보스에게는 최대 HP의 10% 피해"

    def use(self, scene):
        scene.format_screen()


class BackupRestore(Consumable):
    name = "백업 복원"
    desc = "HP를 최대 HP의 50%만큼 회복"

    def use(self, scene):
        scene.player.heal(scene.player.max_hp * config.BACKUP_HEAL_RATIO)


CONSUMABLE_TYPES = (Format, BackupRestore)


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
                 n=config.AUGMENT_CHOICES, max_slots=config.MAX_SKILL_SLOTS, consumable_types=()):
    """선택지 최대 n개를 뽑는다.

    consumable_types는 보관 칸이 비어 있을 때만 넘긴다. 그때 15% 확률로 마지막 자리 1개를
    일회용(종류 중 무작위)으로 채운다(한 번에 최대 1개).
    나머지 자리는 칸마다 스킬/패시브를 50:50으로 정하고 그 종류의 남은 후보에서 무작위로 뽑는다.
    정한 종류에 후보가 없으면 다른 종류에서 뽑고, 둘 다 없으면 그만큼만 돌려준다.
    스킬·패시브 후보가 하나도 없으면 [RecoverHP()].
    """
    skill_c = skill_candidates(skills, skill_types, max_slots)
    passive_c = passive_candidates(passives, passive_types)
    if not skill_c and not passive_c:
        return [RecoverHP()]

    consumable = None
    if consumable_types and rng.random() < config.CONSUMABLE_CHANCE:
        consumable = rng.choice(consumable_types)()
        n -= 1

    choices = []
    for _ in range(n):
        if not skill_c and not passive_c:
            break
        first, second = (skill_c, passive_c) if rng.random() < 0.5 else (passive_c, skill_c)
        pool = first if first else second
        choices.append(pool.pop(rng.randrange(len(pool))))
    if consumable is not None:
        choices.append(consumable)
    return choices
