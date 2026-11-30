"""패시브 5종. 효과 계산은 Player.apply_passives()가 레벨을 보고 한다."""
from passives.base import Passive


class MemoryExpansion(Passive):
    key = "memory"
    name = "메모리 증설"
    desc = "최대 HP +20, 얻는 즉시 그만큼 회복"


class Overclock(Passive):
    key = "overclock"
    name = "오버클럭"
    desc = "모든 스킬 쿨타임 ×0.92 (방화벽 재생 포함)"


class ComputeBoost(Passive):
    key = "compute"
    name = "연산 강화"
    desc = "모든 피해 +10%"


class FastLine(Passive):
    key = "fastline"
    name = "고속 회선"
    desc = "이동 속도 +8%"


class DataCollector(Passive):
    key = "collector"
    name = "데이터 수집기"
    desc = "경험치 흡수 반경 +25%"
