"""스킬 등록표. 레벨업 선택지 후보는 이 순서를 따른다(결정성)."""
from skills.drone import Drone
from skills.firewall import Firewall
from skills.hack import Hack
from skills.overcurrent import Overcurrent
from skills.packet_shot import PacketShot
from skills.server_bombard import ServerBombard

# v2.8: 과전류·서버 폭격을 M5에서 당겨 추가(바이러스·메모리 흡수는 M5)
SKILL_TYPES = (PacketShot, Drone, Hack, Firewall, Overcurrent, ServerBombard)
