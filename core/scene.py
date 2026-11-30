"""장면: PlayScene(게임 상태와 시뮬레이션), GameOverScene."""
import random

import pygame

import config
from core.camera import Camera
from entities.enemies import ENEMY_TYPES
from entities.player import Player
from entities.projectile import PROJECTILE_TYPES
from skills.packet_shot import PacketShot
from systems.spawner import Spawner
from ui import hud, screens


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

    def __init__(self, engine, seed=None):
        self.engine = engine
        self.seed = seed
        self.rng = random.Random(seed)
        self.player = Player()
        self.camera = Camera()
        self.enemies = engine.EnemyPool(ENEMY_TYPES)
        self.projectiles = engine.ProjectilePool(PROJECTILE_TYPES)
        self.skills = [PacketShot()]  # 시작 스킬
        self.spawner = Spawner(self.rng)
        self.kills = 0
        self.elapsed = 0.0      # 게임 시간(초). 일시정지 중에는 멈춤
        self.frame = 0          # 진행한 시뮬레이션 스텝 수
        self.paused = False
        self.game_over = False

    @property
    def simulating(self):
        return not self.paused and not self.game_over

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.paused = not self.paused

    def step(self, dt, move=(0, 0)):
        """고정 dt 한 스텝. move는 (dx, dy) 입력 방향."""
        eng = self.engine
        player = self.player
        enemies = self.enemies
        projectiles = self.projectiles

        player.update_timers(dt)
        player.move(move[0], move[1], dt)

        self.spawner.update(dt, self.elapsed, enemies, player.x, player.y)
        for skill in self.skills:
            skill.update(dt, self)

        eng.move_enemies(enemies, player.x, player.y, dt)
        eng.move_projectiles(projectiles, dt)
        eng.separate_enemies(enemies)
        eng.projectiles_vs_enemies(projectiles, enemies)

        # 여러 마리가 동시에 닿아도 무적 0.5초 동안 한 번만 피해를 받는다.
        player.take_damage(eng.enemies_vs_player(enemies, player.x, player.y, player.radius))

        self.kills += enemies.remove_dead()
        projectiles.remove_dead()
        eng.relocate_far_enemies(enemies, player.x, player.y, config.RELOCATE_DISTANCE)

        self.camera.follow(player.x, player.y)
        self.elapsed += dt
        self.frame += 1

        if not player.alive:
            self.game_over = True
            self.next_scene = GameOverScene(self)

    def draw(self, screen, renderer):
        renderer.draw_world(self)
        hud.draw_hud(screen, self)
        if self.paused:
            screens.draw_paused(screen)


class GameOverScene(Scene):
    """멈춘 게임 화면 위에 결과를 띄운다. R로 같은 설정의 새 판을 시작한다."""

    def __init__(self, play):
        self.play = play

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            self.next_scene = PlayScene(self.play.engine, self.play.seed)

    def draw(self, screen, renderer):
        self.play.draw(screen, renderer)
        screens.draw_game_over(screen, [f"Survived {hud.format_time(self.play.elapsed)}",
                                        f"Kills {self.play.kills}"])
