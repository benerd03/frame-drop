"""게임 루프: 고정 dt(1/60초) 누적 방식."""
import pygame

import config
from core.scene import PlayScene
from engine import load_engine
from systems.load_monitor import count_objects
from ui.debug import FrameStats, draw_debug
from ui.screens import save_screenshot


def read_move():
    """WASD/방향키 입력을 (dx, dy) 방향으로."""
    keys = pygame.key.get_pressed()
    dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
    dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
    return dx, dy


class Game:
    def __init__(self, version="v1", seed=None, dev=False):
        pygame.init()
        pygame.display.set_caption(f"{config.TITLE} ({version}{', dev' if dev else ''})")
        self.screen = pygame.display.set_mode((config.SCREEN_W, config.SCREEN_H))
        self.clock = pygame.time.Clock()
        self.engine = load_engine(version)
        self.renderer = self.engine.Renderer(self.screen)
        self.seed = seed
        self.scene = PlayScene(self.engine, seed, dev)
        self.show_debug = False
        self.stats = FrameStats()

    def run(self):
        accumulator = 0.0
        running = True
        while running:
            raw_time = self.clock.tick(config.FPS_LIMIT) / 1000.0
            self.stats.add(raw_time)
            frame_time = min(raw_time, config.MAX_FRAME_TIME)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                    self.show_debug = not self.show_debug
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_F12:
                    print(f"screenshot: {save_screenshot(self.screen)}")  # 직전에 그린 화면
                else:
                    self.scene.handle_event(event)

            if self.scene.simulating:
                accumulator += frame_time
                move = read_move()
                while accumulator >= config.SIM_DT and self.scene.simulating:
                    self.scene.step(config.SIM_DT, move)
                    accumulator -= config.SIM_DT
            else:
                accumulator = 0.0  # 일시정지·게임 오버 중에는 시간을 쌓지 않는다

            if self.scene.next_scene is not None:
                self.scene = self.scene.next_scene
                accumulator = 0.0

            self.scene.draw(self.screen, self.renderer)
            if self.show_debug:
                play = getattr(self.scene, "play", self.scene)  # GameOverScene은 멈춘 판을 가진다
                draw_debug(self.screen, self.stats, count_objects(play), self.engine.name)
            pygame.display.flip()

        pygame.quit()
