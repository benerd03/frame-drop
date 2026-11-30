"""스킬 등록표. 레벨업 선택지 후보는 이 순서를 따른다(결정성)."""
from skills.drone import Drone
from skills.firewall import Firewall
from skills.hack import Hack
from skills.packet_shot import PacketShot

SKILL_TYPES = (PacketShot, Drone, Hack, Firewall)
