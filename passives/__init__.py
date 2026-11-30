"""패시브 등록표. 레벨업 선택지 후보는 이 순서를 따른다(결정성)."""
from passives.defs import ComputeBoost, DataCollector, FastLine, MemoryExpansion, Overclock

PASSIVE_TYPES = (MemoryExpansion, Overclock, ComputeBoost, FastLine, DataCollector)
