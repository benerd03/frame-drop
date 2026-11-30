"""데이터 조각(경험치). 개별 위치·값은 systems/experience.py의 PickupField가 가진다.

LOAD에 세지 않으므로 engine/ 풀이 아니라 모든 버전이 같은 코드를 쓴다.
"""
import config
from entities.base import GameObject


class Pickup(GameObject):
    radius = config.PICKUP_RADIUS
    color = config.COLOR_PICKUP


class DataFragment(Pickup):
    pull_speed = config.PICKUP_PULL_SPEED
