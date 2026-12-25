
import pygame
import random

pygame.init()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 40, 0)

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Alien Invader")

# Game settings
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 55)

# Player class
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((30, 30))
        self.image.fill(GREEN)

        self.rect = self.image.get_rect()
        self.rect.center = (400, 550)

        self.speed = 5

    def update(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed

        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

        if keys[pygame.K_SPACE]:
            self.shoot()

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.top)
        all_sprites.add(bullet)
        bullets.add(bullet)


# Bullet class
class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface((5, 10))
        self.image.fill(RED)

        self.rect = self.image.get_rect()
        self.rect.center = (x, y)

        self.speed = 10

    def update(self):
        self.rect.y -= self.speed

        if self.rect.bottom < 0:
            self.kill()


# Alien class
class Alien(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        self.image = pygame.Surface((30, 30))
        self.image.fill(GREEN)

        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - 30)
        self.rect.y = random.randint(-100, -40)

        self.speed = 2

    def update(self):
        self.rect.y += self.speed

        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


# Sprite groups
all_sprites = pygame.sprite.Group()
bullets = pygame.sprite.Group()
aliens = pygame.sprite.Group()

player = Player()
all_sprites.add(player)

# Game variables
score = 0
running = True
game_over = False
game_started = False

# Main game loop
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                game_started = True

            if event.key == pygame.K_r and game_over:
                score = 0
                game_over = False
                game_started = False

                all_sprites.empty()
                bullets.empty()
                aliens.empty()

                player = Player()
                all_sprites.add(player)

    if game_started and not game_over:
        all_sprites.update()

        # Spawn aliens
        if random.randint(1, 30) == 1:
            alien = Alien()
            all_sprites.add(alien)
            aliens.add(alien)

        # Bullet collision
        hits = pygame.sprite.groupcollide(
            bullets, aliens, True, True
        )

        for hit in hits:
            score += 10

        # Alien-player collision
        if pygame.sprite.spritecollide(
            player, aliens, True
        ):
            game_over = True

    # Draw screen
    screen.fill(DARK_GREEN)

    if not game_started:
        start_text = font.render(
            "Press SPACE to Start", True, WHITE
        )
        screen.blit(start_text, (150, 250))

    elif game_over:
        game_over_text = font.render(
            "GAME OVER - Press R", True, WHITE
        )
        screen.blit(game_over_text, (100, 250))

    else:
        all_sprites.draw(screen)

        score_text = font.render(
            f"Score: {score}", True, WHITE
        )
        screen.blit(score_text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()