"""v1~v3 렌더링: pygame 도형 그리기."""
import math

import pygame

import config
from assets.sprites import BLINK, DEV, IDLE, PALETTE, WALK1, WALK2
from assets.sprites_enemies import PALETTE as ENEMY_PALETTE, SLIME_ANIM
from assets.sprites_pickups import FRAGMENT_ANIM, PALETTE as PICKUP_PALETTE
from entities.enemies import SLIME
from entities.projectile import DRONE
from ui.pixel_sprites import PixelAnim, blit_center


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
        # 일반 플레이용 그림(GDD v2.7). 벤치마크는 False로 두어 v1 측정 때 그림 그대로 그린다.
        # - 피격 흰색(ART.md 규칙 7): EnemyPool은 바꾸지 않고 렌더러가 uid별 HP를 지난 그리기와 비교해
        #   "최근 피격 uid → 게임 시각"을 기록한다.
        # - 드론: 청록 삼각형, 총구 섬광, 탄 궤적선, 패킷 샷과 구분되는 드론 탄.
        self.play_visuals = True
        self._prev_hp = {}   # uid → 지난 그리기 때 HP
        self._hit_at = {}    # uid → 마지막으로 HP가 줄어든 게임 시각(scene.elapsed)
        # 도트 그림(GDD v2.9, 일반 플레이 전용). 시작할 때 배율 3으로 한 번만 만든다.
        self.player_anim = PixelAnim([IDLE, BLINK, WALK1, WALK2], PALETTE)
        self.enemy_anims = {SLIME: PixelAnim(SLIME_ANIM, ENEMY_PALETTE)}  # handoff-01, 36 px
        self.fragment_anim = PixelAnim(FRAGMENT_ANIM, PICKUP_PALETTE)  # 데이터 조각 마름모 + 반짝임
        self._hack_fill = {}  # 반경 → 해킹 범위 반투명 채움 Surface (레벨이 바뀔 때만 새로 만든다)
        # 플레이어 걷기·방향은 렌더러가 위치 변화로 판단한다(Player는 바꾸지 않음)
        self._p_pos = None
        self._p_moved_at = -1.0
        self._p_left = False

    def draw_world(self, scene):
        cam = scene.camera
        ox, oy = cam.offset
        sx, sy = scene.developer.shake_offset()  # 중간보스 등장 흔들림(그림에만)
        ox += sx
        oy += sy
        self._draw_grid(ox, oy)
        play = self.play_visuals
        if play:
            for skill in scene.skills:  # 해킹 범위는 바닥에 놓인 표시라 개체보다 먼저 그린다
                if skill.key == "hack":
                    self._draw_hack_zone(skill.stats[0], scene.player, ox, oy, scene.elapsed)
            self._draw_pickups_sprite(scene.pickups, ox, oy, scene.elapsed)
        else:
            self._draw_pickups(scene.pickups, ox, oy)
        if play:
            self._track_hits(scene.enemies, scene.elapsed)
            self._draw_enemies_sprite(scene.enemies, ox, oy, scene.elapsed, scene.player.x)
        else:
            self._draw_enemies(scene.enemies, ox, oy)
        if scene.boss is not None:
            self._draw_boss(scene.boss, ox, oy)
        if play:
            self._draw_player_sprite(scene.player, ox, oy, scene.elapsed)
        else:
            self._draw_player(scene.player, ox, oy)
        if play:
            self._draw_ally_projectiles(scene.projectiles, ox, oy)
        else:
            self._draw_projectiles(scene.projectiles, ox, oy)
        self._draw_projectiles(scene.boss_bullets, ox, oy)
        if play:
            self._draw_skill_shapes_play(scene, ox, oy)
        else:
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

    def _draw_skill_shapes_play(self, scene, ox, oy):
        """일반 플레이: 드론은 삼각형·총구 섬광·궤적선으로, 나머지 스킬은 원 그대로."""
        circle = pygame.draw.circle
        screen = self.screen
        for skill in scene.skills:
            if skill.key == "drone":
                self._draw_drones(skill, scene, ox, oy)
                continue
            if skill.key == "hack":
                continue  # draw_world에서 바닥 표시로 먼저 그림
            for x, y, r, color, width in skill.shapes(scene):
                circle(screen, color, (x + ox, y + oy), r, width)

    def _draw_drones(self, drone, scene, ox, oy):
        screen = self.screen
        now = scene.elapsed
        p = scene.player
        s = config.DRONE_TRI_SIZE
        for k, (x, y) in enumerate(drone.positions(p.x, p.y)):
            sx, sy = x + ox, y + oy
            a = drone.facing(k)
            ca, sa = math.cos(a), math.sin(a)
            shot = drone.last_shots[k] if k < len(drone.last_shots) else None
            age = now - shot[0] if shot is not None else None
            if age is not None and age < config.DRONE_TRACER_TIME:
                _, _, hx, hy = shot
                pygame.draw.line(screen, config.COLOR_DRONE_SHOT,
                                 (sx + ca * s, sy + sa * s), (hx + ox, hy + oy), 1)
            # 앞을 향한 삼각형: 꼭짓점 1개(앞) + 뒤쪽 2개
            back = s * 0.7
            pts = [(sx + ca * s, sy + sa * s),
                   (sx - ca * back - sa * back, sy - sa * back + ca * back),
                   (sx - ca * back + sa * back, sy - sa * back - ca * back)]
            pygame.draw.polygon(screen, config.COLOR_ALLY_SKILL, pts)
            if age is not None and age < config.DRONE_MUZZLE_TIME:
                pygame.draw.circle(screen, config.COLOR_FLASH,
                                   (sx + ca * (s + 4), sy + sa * (s + 4)), 4)

    def _draw_ally_projectiles(self, pool, ox, oy):
        """일반 플레이: 패킷 샷 탄은 청록 원 + 흰 중심(ART.md), 드론 탄은 진행 방향 짧은 선(#BFF8FF)."""
        circle = pygame.draw.circle
        line = pygame.draw.line
        screen = self.screen
        cyan = config.COLOR_ALLY_SKILL
        shot = config.COLOR_DRONE_SHOT
        half = config.DRONE_BULLET_LEN / 2
        for x, y, vx, vy, r, k in zip(pool.x, pool.y, pool.vx, pool.vy, pool.radius, pool.kind):
            sx, sy = x + ox, y + oy
            if k == DRONE:
                v = math.hypot(vx, vy) or 1.0
                dx, dy = vx / v * half, vy / v * half
                line(screen, shot, (sx - dx, sy - dy), (sx + dx, sy + dy), 2)
            else:
                circle(screen, cyan, (sx, sy), r)
                circle(screen, (255, 255, 255), (sx, sy), max(1, r // 2))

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

    def _track_hits(self, pool, now):
        """지난 그리기보다 HP가 줄어든 적의 uid에 지금 시각을 기록한다. 사라진 적은 지운다."""
        prev = self._prev_hp
        hit_at = self._hit_at
        cur = dict(zip(pool.uid, pool.hp))
        for u, h in cur.items():
            old = prev.get(u)
            if old is not None and h < old:
                hit_at[u] = now
        self._prev_hp = cur
        limit = now - config.HIT_WHITE_TIME
        for u in [u for u, t in hit_at.items() if u not in cur or t < limit]:
            del hit_at[u]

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

    def _draw_player_sprite(self, player, ox, oy, now):
        """일반 플레이: 게이머 도트(48 px). 대기 중 2초마다 깜빡임 0.15초, 이동 중 WALK1/WALK2 0.2초,
        왼쪽으로 움직이면 좌우 반전(ART.md "캐릭터 도트"). 무적 깜빡임 프레임은 흰색 판. 충돌 r12 그대로."""
        pos = (player.x, player.y)
        if self._p_pos is not None and pos != self._p_pos:
            dx = player.x - self._p_pos[0]
            if dx != 0:
                self._p_left = dx < 0
            self._p_moved_at = now
        self._p_pos = pos
        if now - self._p_moved_at <= config.PLAYER_MOVING_HOLD:
            frame = 2 + int(now / config.PLAYER_WALK_FRAME) % 2
        elif now % config.PLAYER_BLINK_EVERY >= config.PLAYER_BLINK_EVERY - config.PLAYER_BLINK_TIME:
            frame = 1
        else:
            frame = 0
        hurt = player.invuln > 0 and int(player.invuln * 20) % 2 == 0
        surf = self.player_anim.get(frame, flip=self._p_left, white=hurt)
        blit_center(self.screen, surf, player.x + ox, player.y + oy)

    def _draw_enemies_sprite(self, pool, ox, oy, now, player_x):
        """일반 플레이: 도트가 있는 적은 도트로(handoff-01). 프레임 = (int(게임 시각 / 0.15) + uid) % 4,
        플레이어보다 오른쪽이면 좌우 반전, 그림 가운데 = 충돌 원 중심(3px 반올림). 충돌 r10 그대로.
        피격 뒤 0.08초 안의 적은 같은 프레임의 흰색 판(외곽선 K는 그대로). 도트가 없는 종류는 원(피격 시 흰 원)."""
        circle = pygame.draw.circle
        screen = self.screen
        blit = screen.blit
        colors = [t.color for t in pool.types]
        anims = self.enemy_anims
        hit_at = self._hit_at
        white = config.COLOR_HIT_WHITE
        limit = now - config.HIT_WHITE_TIME
        tick = int(now / config.ENEMY_ANIM_FRAME)
        w, h = screen.get_size()
        m = 30  # 화면 밖 건너뛰기 여유(px): 가장 큰 도트의 절반 이상
        step = config.PIXEL_SCALE
        for x, y, r, k, u in zip(pool.x, pool.y, pool.radius, pool.kind, pool.uid):
            sx = x + ox
            sy = y + oy
            if sx < -m or sx > w + m or sy < -m or sy > h + m:
                continue
            t = hit_at.get(u)
            hit = t is not None and t > limit
            anim = anims.get(k)
            if anim is None:
                circle(screen, white if hit else colors[k], (sx, sy), r)
                continue
            surf = anim.get(tick + u, flip=x > player_x, white=hit)
            sw, sh = surf.get_size()
            blit(surf, (int(round(sx / step)) * step - sw // 2, int(round(sy / step)) * step - sh // 2))

    def _draw_pickups_sprite(self, field, ox, oy, now):
        """일반 플레이: 데이터 조각을 #BFF8FF 작은 마름모로(ART.md), 1.6초마다 0.2초 반짝임.
        조각마다 위치로 반짝이는 때를 엇갈린다. 흡수 판정 r5 그대로."""
        blit = self.screen.blit
        normal = self.fragment_anim.get(0)
        sparkle = self.fragment_anim.get(1)
        half = normal.get_width() / 2
        w, h = self.screen.get_size()
        every = config.PICKUP_SPARKLE_EVERY
        on = every - config.PICKUP_SPARKLE_TIME
        step = config.PIXEL_SCALE
        for x, y in zip(field.x, field.y):
            sx = x + ox
            sy = y + oy
            if -half <= sx <= w + half and -half <= sy <= h + half:
                phase = ((int(x) * 7 + int(y) * 13) % 16) / 16 * every
                surf = sparkle if (now + phase) % every >= on else normal
                blit(surf, (int(round((sx - half) / step)) * step, int(round((sy - half) / step)) * step))

    def _hack_fill_surface(self, radius):
        """반경 radius의 반투명 보라 원. 1/3 크기로 그린 뒤 transform.scale로 3배(가장자리가 3px 계단)."""
        surf = self._hack_fill.get(radius)
        if surf is None:
            step = config.PIXEL_SCALE
            n = int(round(radius / step))
            small = pygame.Surface((2 * n + 1, 2 * n + 1), pygame.SRCALPHA)
            pygame.draw.circle(small, (*config.COLOR_HACK_ZONE, config.HACK_ZONE_FILL_ALPHA), (n, n), n)
            surf = pygame.transform.scale(small, ((2 * n + 1) * step, (2 * n + 1) * step))
            self._hack_fill[radius] = surf
        return surf

    def _draw_hack_zone(self, radius, player, ox, oy, now):
        """일반 플레이: 해킹 범위 = #9B7BFF 반투명 채움 + 천천히 도는 점선 테두리(3px 사각 칸, ART.md).
        범위 판정(반경)은 그대로. 0·1 글자와 보라 물들이기는 M6."""
        step = config.PIXEL_SCALE
        cx = player.x + ox
        cy = player.y + oy
        fill = self._hack_fill_surface(radius)
        half = fill.get_width() / 2
        left = int(round((cx - half) / step)) * step
        top = int(round((cy - half) / step)) * step
        self.screen.blit(fill, (left, top))
        # 점선: 둘레를 3px 칸으로 나눠, 칸 묶음을 하나 걸러 칠한다. 게임 시각으로 돌아 일시정지 중엔 멈춘다.
        mid_x = left + half
        mid_y = top + half
        samples = max(1, int(math.tau * radius / step)) * 2  # 칸 크기의 절반 간격으로 짚어 대각선에서도 끊기지 않게
        dashes = config.HACK_ZONE_DASHES
        rot = now * config.HACK_ZONE_TURN * math.tau
        cells = set()
        for i in range(samples):
            if (i * dashes * 2 // samples) % 2:
                continue
            a = rot + i / samples * math.tau
            # 채움과 같은 3px 격자 칸(left, top 기준)에 맞춘다
            cells.add((left + math.floor((mid_x + math.cos(a) * radius - left) / step) * step,
                       top + math.floor((mid_y + math.sin(a) * radius - top) / step) * step))
        color = config.COLOR_HACK_ZONE
        rect = self.screen.fill
        for x, y in cells:
            rect(color, (x, y, step, step))

