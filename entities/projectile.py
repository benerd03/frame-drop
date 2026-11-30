"""투사체 종류 정의. 개별 위치·속도·수명은 ProjectilePool이 가진다."""
import config
from entities.base import GameObject


class Projectile(GameObject):
    radius = config.PROJECTILE_RADIUS
    color = config.COLOR_PROJECTILE
    speed = 0.0
    lifetime = 0.0


class PacketBullet(Projectile):
    speed = config.PACKET_SPEED
    lifetime = config.PACKET_LIFETIME


# 풀의 kind 열은 이 표의 인덱스다.
PROJECTILE_TYPES = (PacketBullet,)
PACKET = 0
