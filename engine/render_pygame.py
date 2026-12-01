"""v1~v3 렌더링: pygame 도형 그리기."""
import math

import pygame

import config
from assets.sprites import DEV, PALETTE


def sprite_surface(rows, palette, scale):
    """도트 데이터(글자 하나 = 픽셀 하나, "." = 투명)를 배율 scale의 Surface로. 시작할 때 한 번만 만든다."""
    h, w = len(rows), len(rows[0])
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                surf.set_at((x, y), pygame.Color(palette[ch]))
    return pygame.transform.scale(surf, (w * scale, h * scale))


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.boss_sprite = sprite_surface(DEV, PALETTE, config.BOSS_SPRITE_SCALE)

    def draw_world(self, scene):
        cam = scene.camera
        ox, oy = cam.offset
        sx, sy = scene.developer.shake_offset()  # 중간보스 등장 흔들림(그림에만)
        ox += sx
        oy += sy
        self._draw_grid(ox, oy)
        self._draw_pickups(scene.pickups, ox, oy)
        self._draw_enemies(scene.enemies, ox, oy)
        if scene.boss is not None:
            self._draw_boss(scene.boss, ox, oy)
        self._draw_player(scene.player, ox, oy)
        self._draw_projectiles(scene.projectiles, ox, oy)
        self._draw_projectiles(scene.boss_bullets, ox, oy)
        self._draw_skill_shapes(scene, ox, oy)
        scene.effects.draw(self.screen, ox, oy)

    def _draw_boss(self, boss, ox, oy):
        """개발자 도트(배율 3)와 빨간 테두리 원. 위아래로 2 px 흔들린다. 충돌은 원 r28 그대로."""
        x = boss.x + ox
        y = boss.y + oy
        pygame.draw.circle(self.screen, config.COLOR_BOSS_BORDER, (x, y), boss.radius + 4, 2)
        bob = round(config.BOSS_BOB * math.sin(boss.age * math.tau))
        self.screen.blit(self.boss_sprite, self.boss_sprite.get_rect(center=(x, y + bob)))

    def _draw_skill_shapes(self, scene, ox, oy):
        """드론·해킹 범위·실드처럼 스킬이 내놓는 원들."""
        circle = pygame.draw.circle
        screen = self.screen
        for skill in scene.skills:
            for x, y, r, color, width in skill.shapes(scene):
                circle(screen, color, (x + ox, y + oy), r, width)

    def _draw_projectiles(self, pool, ox, oy):
        circle = pygame.draw.circle
        screen = self.screen
        colors = [t.color for t in pool.types]
        for x, y, r, k in zip(pool.x, pool.y, pool.radius, pool.kind):
            circle(screen, colors[k], (x + ox, y + oy), r)

    def _draw_pickups(self, field, ox, oy):
        circle = pygame.draw.circle
        screen = self.screen
        color, r = field.kind.color, field.kind.radius
        w, h = screen.get_size()
        for x, y in zip(field.x, field.y):
            sx = x + ox
            sy = y + oy
            if -r <= sx <= w + r and -r <= sy <= h + r:  # 사라지지 않고 쌓이므로 화면 밖은 건너뜀
                circle(screen, color, (sx, sy), r)

    def _draw_enemies(self, pool, ox, oy):
        circle = pygame.draw.circle
        screen = self.screen
        colors = [t.color for t in pool.types]
        for x, y, r, k in zip(pool.x, pool.y, pool.radius, pool.kind):
            circle(screen, colors[k], (x + ox, y + oy), r)

    def _draw_grid(self, ox, oy):
        screen = self.screen
        screen.fill(config.COLOR_BG)
        g = config.GRID_SIZE
        w, h = screen.get_size()
        start_x = int(ox % g)
        start_y = int(oy % g)
        for x in range(start_x, w, g):
            pygame.draw.line(screen, config.COLOR_GRID, (x, 0), (x, h))
        for y in range(start_y, h, g):
            pygame.draw.line(screen, config.COLOR_GRID, (0, y), (w, y))

    def _draw_player(self, player, ox, oy):
        # 무적 중에는 깜빡여서 피격을 알린다.
        blink = player.invuln > 0 and int(player.invuln * 20) % 2 == 0
        color = config.COLOR_PLAYER_HURT if blink else player.color
        pygame.draw.circle(self.screen, color, (player.x + ox, player.y + oy), player.radius)
