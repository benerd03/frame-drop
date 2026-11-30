"""적 종류 정의. 수치와 행동 규칙만 두고, 개별 위치·HP는 EnemyPool이 가진다."""
import config
from entities.base import GameObject

# 이동 규칙
CHASE = "chase"  # 플레이어를 향해 직선 추적


class Enemy(GameObject):
    hp = 1
    speed = 0.0
    contact_damage = 0
    xp = 0
    move_kind = CHASE


class GlitchSlime(Enemy):
    hp = config.SLIME_HP
    speed = config.SLIME_SPEED
    radius = config.SLIME_RADIUS
    contact_damage = config.SLIME_CONTACT_DAMAGE
    xp = 1
    color = config.COLOR_SLIME
    move_kind = CHASE


# 풀의 kind 열은 이 표의 인덱스다. 새 적은 뒤에 추가한다.
ENEMY_TYPES = (GlitchSlime,)
SLIME = 0
