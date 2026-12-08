"""버전 교체 지점.

GDD "기술 구조"의 모듈 조합 표대로 풀 저장소·이동·충돌·렌더링 모듈을 묶어 돌려준다.
게임 코드는 이 묶음(Engine)만 통해 엔진 모듈을 쓴다.
"""
from types import SimpleNamespace

# 구현된 버전만 둔다. v3~v4는 M4, v5는 M6에서 추가한다.
SUPPORTED_VERSIONS = ("v1", "v2")


def load_engine(version="v1"):
    if version not in SUPPORTED_VERSIONS:
        raise ValueError(f"아직 구현하지 않은 버전: {version} (지원: {SUPPORTED_VERSIONS})")

    if version == "v1":
        from engine import pool_list as pool
        from engine import movement_py as movement
        from engine import collision_v1 as collision
        from engine import render_pygame as render
    elif version == "v2":  # v1에서 충돌만 공간 해싱으로
        from engine import pool_list as pool
        from engine import movement_py as movement
        from engine import collision_v2 as collision
        from engine import render_pygame as render

    return SimpleNamespace(
        name=version,
        EnemyPool=pool.EnemyPool,
        ProjectilePool=pool.ProjectilePool,
        move_enemies=movement.move_enemies,
        move_projectiles=movement.move_projectiles,
        relocate_far_enemies=movement.relocate_far_enemies,
        knockback=movement.knockback,
        separate_enemies=collision.separate_enemies,
        projectiles_vs_enemies=collision.projectiles_vs_enemies,
        damage_in_radius=collision.damage_in_radius,
        enemies_vs_player=collision.enemies_vs_player,
        Renderer=render.Renderer,
    )
