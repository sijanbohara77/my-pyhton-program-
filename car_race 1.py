import random
import sys
import pygame as pg

WIDTH, HEIGHT = 800, 600
ROAD_WIDTH = 400
ROAD_LEFT = (WIDTH - ROAD_WIDTH) // 2
ROAD_RIGHT = ROAD_LEFT + ROAD_WIDTH
LANE_COUNT = 3
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT
FPS = 60

WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
GREEN = (16, 160, 16)
YELLOW = (240, 220, 0)
RED = (220, 20, 20)
BLUE = (20, 120, 220)
DARK_GRAY = (30, 30, 30)

PLAYER_SPEED = 7
OBSTACLE_SPEED = 5
SPAWN_INTERVAL = 120  # frames


def clamp(value, minimum, maximum):
    return max(minimum, min(value, maximum))


class Car:
    def __init__(self, x, y, width, height, color):
        self.rect = pg.Rect(x, y, width, height)
        self.color = color

    def draw(self, surface):
        pg.draw.rect(surface, self.color, self.rect, border_radius=8)
        head = (self.rect.centerx, self.rect.top - 8)
        pg.draw.polygon(surface, self.color, [(self.rect.left + 10, self.rect.top), head, (self.rect.right - 10, self.rect.top)])


class Player(Car):
    def __init__(self):
        x = ROAD_LEFT + LANE_WIDTH // 2 - 20
        y = HEIGHT - 140
        super().__init__(x, y, 40, 70, BLUE)
        self.speed = PLAYER_SPEED

    def move(self, dx):
        self.rect.x += dx * self.speed
        self.rect.x = clamp(self.rect.x, ROAD_LEFT + 10, ROAD_RIGHT - self.rect.width - 10)


class Obstacle(Car):
    def __init__(self, lane_index):
        x = ROAD_LEFT + lane_index * LANE_WIDTH + (LANE_WIDTH - 40) // 2
        y = -90
        super().__init__(x, y, 40, 70, RED)
        self.speed = OBSTACLE_SPEED

    def update(self):
        self.rect.y += self.speed


class Game:
    def __init__(self):
        pg.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        pg.display.set_caption("Car Racing Game")
        self.clock = pg.time.Clock()
        self.font = pg.font.Font(None, 36)
        self.large_font = pg.font.Font(None, 72)
        self.player = Player()
        self.obstacles = []
        self.frame_count = 0
        self.score = 0
        self.speed = OBSTACLE_SPEED
        self.state = "menu"

    def draw_road(self):
        self.screen.fill(GREEN)
        pg.draw.rect(self.screen, DARK_GRAY, (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT))
        pg.draw.rect(self.screen, WHITE, (ROAD_LEFT + 5, 0, 10, HEIGHT))
        pg.draw.rect(self.screen, WHITE, (ROAD_RIGHT - 15, 0, 10, HEIGHT))
        for i in range(25):
            line_x = WIDTH // 2 - 5
            line_y = i * 80 - (self.frame_count * 5 % 80)
            pg.draw.rect(self.screen, YELLOW, (line_x, line_y, 10, 40))

    def draw_text(self, text, x, y, size=36, color=WHITE):
        font = pg.font.Font(None, size)
        rendered = font.render(text, True, color)
        self.screen.blit(rendered, (x, y))

    def spawn_obstacle(self):
        lane = random.randrange(LANE_COUNT)
        self.obstacles.append(Obstacle(lane))

    def reset(self):
        self.player = Player()
        self.obstacles = []
        self.frame_count = 0
        self.score = 0
        self.speed = OBSTACLE_SPEED
        self.state = "playing"

    def handle_input(self):
        keys = pg.key.get_pressed()
        dx = 0
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            dx = -1
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            dx = 1
        self.player.move(dx)

    def update(self):
        if self.state != "playing":
            return
        self.frame_count += 1
        if self.frame_count % SPAWN_INTERVAL == 0:
            self.spawn_obstacle()
        for obstacle in self.obstacles:
            obstacle.update()
        self.obstacles = [obs for obs in self.obstacles if obs.rect.y < HEIGHT]
        self.score = self.frame_count // FPS
        if any(obs.rect.colliderect(self.player.rect) for obs in self.obstacles):
            self.state = "gameover"

    def draw_menu(self):
        self.draw_road()
        title = self.large_font.render("CAR RACING", True, WHITE)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
        self.draw_text("Press SPACE to Start", WIDTH // 2 - 180, 320)
        self.draw_text("Use LEFT/RIGHT or A/D to steer", WIDTH // 2 - 210, 380)

    def draw_game(self):
        self.draw_road()
        self.player.draw(self.screen)
        for obs in self.obstacles:
            obs.draw(self.screen)
        self.draw_text(f"Time: {self.score}s", 20, 20)
        self.draw_text("Avoid the cars!", 20, 60)

    def draw_gameover(self):
        self.draw_road()
        self.player.draw(self.screen)
        for obs in self.obstacles:
            obs.draw(self.screen)
        overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        overlay.fill((0, 0, 0, 160))
        self.screen.blit(overlay, (0, 0))
        self.draw_text("GAME OVER", WIDTH // 2 - 140, 180, size=72, color=RED)
        self.draw_text(f"Survived: {self.score} seconds", WIDTH // 2 - 180, 280)
        self.draw_text("Press R to Restart", WIDTH // 2 - 160, 360)
        self.draw_text("Press ESC to Quit", WIDTH // 2 - 160, 410)

    def run(self):
        while True:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    sys.exit()
                if event.type == pg.KEYDOWN:
                    if self.state == "menu" and event.key == pg.K_SPACE:
                        self.reset()
                    if self.state == "gameover" and event.key == pg.K_r:
                        self.reset()
                    if event.key == pg.K_ESCAPE:
                        pg.quit()
                        sys.exit()
            self.handle_input()
            self.update()
            if self.state == "menu":
                self.draw_menu()
            elif self.state == "playing":
                self.draw_game()
            elif self.state == "gameover":
                self.draw_gameover()
            pg.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    Game().run()
