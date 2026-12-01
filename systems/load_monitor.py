"""LOAD 계산 (GDD "LOAD와 보스").

LOAD = (적 + 투사체 + 드론 + 이펙트) / LOAD_CAP × 100
데이터 조각과 해킹 범위처럼 상시 표시되는 것은 세지 않는다.
"""


def count_objects(scene):
    """LOAD에 세는 오브젝트 수. 벤치마크 CSV의 total_objects도 이 값이다."""
    return (scene.enemies.count
            + scene.projectiles.count
            + sum(skill.load_count() for skill in scene.skills))
