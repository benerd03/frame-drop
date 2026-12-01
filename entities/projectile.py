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


class DroneBullet(Projectile):
    """공격 드론 탄. 탄속·수명은 패킷 샷과 같다."""
    speed = config.PACKET_SPEED
    lifetime = config.PACKET_LIFETIME
    color = config.COLOR_DRONE


class BossBullet(Projectile):
    """중간보스 탄. 플레이어만 맞히므로 일반 투사체와 다른 풀(scene.boss_bullets)에 둔다.

    탄속·피해는 등장 차수에 따라 달라서 생성할 때 정한다.
    """
    radius = config.BOSS_BULLET_RADIUS
    lifetime = config.BOSS_BULLET_LIFETIME
    color = config.COLOR_BOSS_BULLET


# 풀의 kind 열은 이 표의 인덱스다.
PROJECTILE_TYPES = (PacketBullet, DroneBullet)
PACKET = 0
DRONE = 1

BOSS_PROJECTILE_TYPES = (BossBullet,)
BOSS_BULLET = 0
