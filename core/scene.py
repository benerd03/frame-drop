"""장면: PlayScene(게임 상태와 시뮬레이션), GameOverScene."""
import random

import pygame

import config
from core.camera import Camera
from entities.effect import EffectPool, HitFlash
from entities.enemies import ENEMY_TYPES
from entities.player import Player
from entities.projectile import BOSS_PROJECTILE_TYPES, PROJECTILE_TYPES
from passives import PASSIVE_TYPES
from skills import SKILL_TYPES
from skills.packet_shot import PacketShot
from systems.augment import CONSUMABLE_TYPES, roll_choices
from systems.developer import Developer
from systems.experience import Experience, PickupField
from systems.load_monitor import LoadMonitor, count_objects
from systems.spawner import Spawner
from ui import hud, screens
from ui.levelup_menu import LevelUpMenu


class Scene:
    next_scene = None  # 값이 있으면 Game이 장면을 바꾼다

    @property
    def simulating(self):
        """True면 Game이 고정 dt 스텝을 진행한다."""
        return False

    def handle_event(self, event):
        pass

    def step(self, dt, move):
        pass

    def draw(self, screen, renderer):
        pass


class PlayScene(Scene):
    """시뮬레이션 상태. 화면 없이도 step()만으로 돌릴 수 있다(테스트용)."""

    def __init__(self, engine, seed=None, dev=False):
        self.engine = engine
        self.seed = seed
        self.dev = dev
        self.rng = random.Random(seed)  # 적 스폰
        # 증강 선택용 난수는 따로 둔다: 무엇을 골랐는지가 적 배치를 바꾸지 않게
        self.augment_rng = random.Random(None if seed is None else f"{seed}:augment")
        # 스킬 안의 무작위(서버 폭격 위치)도 따로: 스킬이 무엇을 노렸는지가 적 배치를 바꾸지 않게
        self.skill_rng = random.Random(None if seed is None else f"{seed}:skill")
        self.player = Player()
        self.camera = Camera()
        self.enemies = engine.EnemyPool(ENEMY_TYPES)
        self.projectiles = engine.ProjectilePool(PROJECTILE_TYPES)
        self.boss_bullets = engine.ProjectilePool(BOSS_PROJECTILE_TYPES)  # 플레이어만 맞히는 탄
        self.pickups = PickupField()
        self.effects = EffectPool()
        self.exp = Experience()
        self.skills = [PacketShot()]  # 시작 스킬
        self.passives = []
        self.hack_zone = (0.0, 0.0)  # (반경, 감속률). 해킹 스킬이 매 스텝 채운다
        self.spawner = Spawner(self.rng)
        self.load = LoadMonitor()
        self.developer = Developer()  # 중간보스 흐름
        self.kills = 0
        self.elapsed = 0.0      # 게임 시간(초). 일시정지·레벨업 창 중에는 멈춤
        self.frame = 0          # 진행한 시뮬레이션 스텝 수
        self.paused = False
        self.game_over = False
        self.pending_levelups = 0
        self.menu = None        # 떠 있는 LevelUpMenu
        self.consumable = None  # 보관 칸(일회용 1개)

    @property
    def simulating(self):
        return not self.paused and not self.game_over and self.menu is None

    @property
    def boss(self):
        """지금 싸우는 중간보스(없으면 None)."""
        return self.developer.boss

    # ── 입력 ──────────────────────────────────────────
    def handle_event(self, event):
        if self.game_over:
            return
        if self.menu is not None:  # 레벨업 창에서는 ESC·F5 무시
            idx = self.menu.handle_event(event)
            if idx is not None:
                self.choose(idx)
            return
        if event.type != pygame.KEYDOWN:
            return
        if event.key == pygame.K_ESCAPE:
            self.paused = not self.paused
        elif event.key == pygame.K_SPACE and not self.paused:
            self.use_consumable()
        elif event.key == pygame.K_F5 and self.dev and not self.paused:
            self.gain_xp(self.exp.needed - self.exp.xp)
        elif event.key == pygame.K_F6 and self.dev and not self.paused:
            self.developer.begin(self)  # LOAD 100% 판정을 바로 통과시킨다

    # ── 레벨업 ────────────────────────────────────────
    def gain_xp(self, amount):
        self.pending_levelups += self.exp.add(amount)
        if self.pending_levelups and self.menu is None and not self.game_over:
            self._open_menu()

    def grant_levels(self, n):
        """중간보스 보상: 레벨을 n 올리고 증강 선택 창을 n번 연속으로 띄운다."""
        self.exp.add_levels(n)
        self.pending_levelups += n
        if self.menu is None and not self.game_over:
            self._open_menu()

    def _open_menu(self):
        choices = roll_choices(self.augment_rng, self.skills, self.passives,
                               SKILL_TYPES, PASSIVE_TYPES,
                               consumable_types=CONSUMABLE_TYPES if self.consumable is None else ())
        level = self.exp.level - self.pending_levelups + 1
        self.menu = LevelUpMenu(choices, level, remaining=self.pending_levelups - 1)

    def choose(self, idx):
        """레벨업 창에서 idx번 선택지를 고른다. 남은 레벨업이 있으면 다음 창을 띄운다."""
        self.menu.choices[idx].apply(self)
        self.menu = None
        self.pending_levelups -= 1
        if self.pending_levelups:
            self._open_menu()

    # ── 일회용 ────────────────────────────────────────
    def use_consumable(self):
        """보관 중인 일회용을 쓰고 칸을 비운다. 비어 있으면 아무 일도 없다."""
        item, self.consumable = self.consumable, None
        if item is not None:
            item.use(self)

    def format_screen(self):
        """포맷: 화면 안의 일반 적을 전부 처치(경험치는 떨어뜨림), 보스에게 최대 HP의 10% 피해."""
        enemies, cam = self.enemies, self.camera
        hw, hh = config.SCREEN_W / 2, config.SCREEN_H / 2
        xs, ys, rs, hps = enemies.x, enemies.y, enemies.radius, enemies.hp
        for i in range(enemies.count):
            if abs(xs[i] - cam.x) <= hw + rs[i] and abs(ys[i] - cam.y) <= hh + rs[i]:
                hps[i] = 0
        self._collect_dead(enemies.remove_dead())
        if self.boss is not None:
            self.boss.take_damage(self.boss.max_hp * config.FORMAT_BOSS_DAMAGE_RATIO)

    def _collect_dead(self, dead):
        """죽은 적마다 처치 수를 세고 데이터 조각을 떨어뜨린다."""
        for x, y, kind in dead:
            self.kills += 1
            self.pickups.add(x, y, ENEMY_TYPES[kind].xp)

    def on_passives_changed(self):
        """패시브를 얻거나 레벨업했을 때 능력치를 다시 계산한다."""
        self.player.apply_passives(self.passives)

    # ── 피해 ──────────────────────────────────────────
    def hit_player(self, damage):
        """플레이어가 받는 모든 피해의 입구. 무적이면 무시, 방화벽 실드가 있으면 먼저 막는다."""
        player = self.player
        if damage <= 0 or player.invincible or player.invuln > 0 or not player.alive:
            return
        for skill in self.skills:
            if skill.key == "firewall" and skill.block(self):
                return
        player.take_damage(damage)

    # ── 시뮬레이션 ────────────────────────────────────
    def update_world(self, dt):
        """일반 플레이와 벤치마크가 함께 쓰는 부분: 스킬, 이동, 충돌, 제거, 재배치.

        죽은 적의 (x, y, kind) 목록을 돌려준다.
        """
        eng = self.engine
        player = self.player
        enemies = self.enemies
        projectiles = self.projectiles

        self.effects.update(dt)
        for skill in self.skills:
            skill.update(dt, self)

        eng.move_enemies(enemies, player.x, player.y, dt, *self.hack_zone)
        eng.move_projectiles(projectiles, dt)
        eng.separate_enemies(enemies)
        for x, y in eng.projectiles_vs_enemies(projectiles, enemies):
            self.effects.spawn(HitFlash(x, y))

        # 여러 마리(보스·보스 탄 포함)가 동시에 닿아도 무적 0.5초 동안 한 번만 피해를 받는다.
        touch = eng.enemies_vs_player(enemies, player.x, player.y, player.radius)
        touch = max(touch, self.developer.update(dt, self))
        self.hit_player(touch)

        dead = enemies.remove_dead()
        projectiles.remove_dead()
        eng.relocate_far_enemies(enemies, player.x, player.y, config.RELOCATE_DISTANCE)
        return dead

    def step(self, dt, move=(0, 0)):
        """고정 dt 한 스텝. move는 (dx, dy) 입력 방향."""
        player = self.player
        player.update_timers(dt)
        player.move(move[0], move[1], dt)

        if self.developer.spawning_allowed:
            self.spawner.update(dt, self.elapsed, self.enemies, player.x, player.y)
        self._collect_dead(self.update_world(dt))

        gained = self.pickups.update(dt, player.x, player.y, player.radius, player.absorb_radius)

        self.load.update(count_objects(self), self.pickups.count)
        if self.load.boss_ready and self.developer.load_trigger_allowed:  # 처치 뒤 120초 재정비 중엔 판정 안 함
            self.developer.begin(self)
        self.developer.tick_force(dt, self)  # 안전장치: 3분 동안 LOAD 판정이 없으면 경고 뒤 강제 등장
        self.camera.follow(player.x, player.y)
        self.elapsed += dt
        self.frame += 1

        if not player.alive:
            self.game_over = True
            self.next_scene = GameOverScene(self)
        elif gained:
            self.gain_xp(gained)

    def draw(self, screen, renderer):
        renderer.draw_world(self)
        hud.draw_hud(screen, self)
        if self.menu is not None:
            self.menu.draw(screen)
        elif self.paused:
            screens.draw_paused(screen)


class GameOverScene(Scene):
    """멈춘 게임 화면 위에 결과를 띄운다. R로 같은 설정의 새 판을 시작한다."""

    def __init__(self, play):
        self.play = play

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.next_scene = PlayScene(self.play.engine, self.play.seed, self.play.dev)

    def draw(self, screen, renderer):
        self.play.draw(screen, renderer)
        screens.draw_game_over(screen, [f"Survived {hud.format_time(self.play.elapsed)}",
                                        f"Level {self.play.exp.level}",
                                        f"Kills {self.play.kills}"])
