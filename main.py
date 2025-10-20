# platformer.py
# Juego de plataformas simple tipo "Mario" hecho con Pygame
# Requisitos: pip install pygame
import pygame
import sys

# ---------- CONFIG ----------
WIDTH, HEIGHT = 900, 600
FPS = 60
GRAVITY = 0.8
PLAYER_SPEED = 5
JUMP_POWER = 15
FONT_NAME = None
# ----------------------------

pygame.init()
pygame.mixer.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mario")
clock = pygame.time.Clock()
font = pygame.font.SysFont(FONT_NAME, 24)

# --------- COLORS ----------
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
SKY = (135, 206, 235)
GREEN = (76, 187, 23)
BROWN = (101, 67, 33)
GOLD = (255, 215, 0)
RED = (200, 30, 30)
# --------------------------

# ----- Cargar sonidos -----
jump_sound = pygame.mixer.Sound("assets/sounds/jump.wav")
coin_sound = pygame.mixer.Sound("assets/sounds/coin.wav")
enemy_die_sound = pygame.mixer.Sound("assets/sounds/enemy_die.wav")
hit_sound = pygame.mixer.Sound("assets/sounds/hit.wav")


# --- Pantalla de inicio ---
def show_start_screen():
    font_title = pygame.font.SysFont(None, 72)
    font_subtitle = pygame.font.SysFont(None, 36)

    title_text = font_title.render("Super Mario Clone", True, (255, 255, 0))
    start_text = font_subtitle.render("Haz clic o presiona ENTER para empezar", True, (255, 255, 255))

    waiting = True
    while waiting:
        screen.fill((0, 0, 128))  # Fondo azul oscuro
        screen.blit(title_text, (WIDTH // 2 - title_text.get_width() // 2, HEIGHT // 3))
        screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2))

        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                waiting = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False


show_start_screen()


def draw_text(surf, text, size, x, y, color=BLACK):
    f = pygame.font.SysFont(FONT_NAME, size)
    surf.blit(f.render(text, True, color), (x, y))

# ------- Game Objects -------
class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image_right = pygame.image.load("assets/player/mario.png").convert_alpha()
        self.image_right = pygame.transform.scale(self.image_right, (40, 50))
        self.image_left = pygame.transform.flip(self.image_right, True, False)
        self.image = self.image_right
        self.rect = self.image.get_rect(topleft=(x, y))
        self.vel_x = self.vel_y = 0
        self.on_ground = False
        self.score = 0
        self.lives = 3
        self.facing_right = True

    def update(self, platforms, coins, enemies):
        keys = pygame.key.get_pressed()
        self.vel_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.facing_right = True

        self.image = self.image_right if self.facing_right else self.image_left
        self.rect.x += self.vel_x
        self.collide_platforms(self.vel_x, 0, platforms)

        self.vel_y += GRAVITY
        if self.vel_y > 20:
            self.vel_y = 20
        self.rect.y += int(self.vel_y)
        self.on_ground = False
        self.collide_platforms(0, self.vel_y, platforms)

        # --- Monedas ---
        hit_coins = pygame.sprite.spritecollide(self, coins, True)
        if hit_coins:
            self.score += 10 * len(hit_coins)
            coin_sound.play()  

        # --- Enemigos ---
        hit_enemies = pygame.sprite.spritecollide(self, enemies, False)
        for e in hit_enemies:
            if self.vel_y > 0 and self.rect.bottom - e.rect.top < 15:
                e.kill()
                self.vel_y = -JUMP_POWER / 2
                self.score += 50
                enemy_die_sound.play()
            else:
                self.lives -= 1
                hit_sound.play()  
                self.respawn()

    def collide_platforms(self, vel_x, vel_y, platforms):
        for p in platforms:
            if self.rect.colliderect(p.rect):
                if vel_x > 0:
                    self.rect.right = p.rect.left
                if vel_x < 0:
                    self.rect.left = p.rect.right
                if vel_y > 0:
                    self.rect.bottom = p.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                if vel_y < 0:
                    self.rect.top = p.rect.bottom
                    self.vel_y = 0

    def jump(self):
        if self.on_ground:
            self.vel_y = -JUMP_POWER
            self.on_ground = False
            jump_sound.play() 

    def respawn(self):
        self.rect.topleft = (50, HEIGHT - 200)
        self.vel_x = self.vel_y = 0


class Platform(pygame.sprite.Sprite):
    def __init__(self, x, y, w, h=None):
        super().__init__()
        h = 20 if h is None else h
        self.image = pygame.Surface((w, h))
        self.image.fill(BROWN)
        self.rect = self.image.get_rect(topleft=(x, y))

class Coin(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.radius = 10
        self.image = pygame.Surface((self.radius*2, self.radius*2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, GOLD, (self.radius, self.radius), self.radius)
        self.rect = self.image.get_rect(center=(x, y))

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, left_bound, right_bound, speed=2):
        super().__init__()
        self.width, self.height = 36, 36
        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(RED)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.left_bound = left_bound
        self.right_bound = right_bound
        self.speed = speed

    def update(self):
        self.rect.x += self.speed
        if self.rect.left <= self.left_bound or self.rect.right >= self.right_bound:
            self.speed *= -1

# ------- Level Layout -------
def create_level(level_number=1):
    platforms = pygame.sprite.Group()
    coins = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    # Nivel 1
    if level_number == 1:
        platforms.add(Platform(0, HEIGHT - 40, WIDTH, 40))
        platforms.add(Platform(50, HEIGHT - 140, 150))
        platforms.add(Platform(260, HEIGHT - 220, 150))
        platforms.add(Platform(420, HEIGHT - 180, 120))
        platforms.add(Platform(580, HEIGHT - 300, 160))
        platforms.add(Platform(760, HEIGHT - 220, 110))
        platforms.add(Platform(250, HEIGHT - 420, 120))
        platforms.add(Platform(370, HEIGHT - 360, 120))
        platforms.add(Platform(490, HEIGHT - 420, 120))

        coins_positions = [
            (90, HEIGHT - 180), (300, HEIGHT - 280), (450, HEIGHT - 210),
            (650, HEIGHT - 330), (800, HEIGHT - 250), (410, HEIGHT - 460),
            (510, HEIGHT - 460)
        ]
        for x, y in coins_positions:
            coins.add(Coin(x, y))

        enemies.add(Enemy(200, HEIGHT - 76 - 36, 180, 340, speed=2))
        enemies.add(Enemy(540, HEIGHT - 76 - 36, 540, 740, speed=3))
        enemies.add(Enemy(460, HEIGHT - 300 - 36, 420, 560, speed=2))

    # Nivel 2
    elif level_number == 2:
        platforms.add(Platform(0, HEIGHT - 40, WIDTH, 40))
        platforms.add(Platform(100, HEIGHT - 160, 170))
        platforms.add(Platform(320, HEIGHT - 240, 140))
        platforms.add(Platform(520, HEIGHT - 320, 180))
        platforms.add(Platform(720, HEIGHT - 240, 140))
        platforms.add(Platform(920, HEIGHT - 400, 180))  

        coins_positions = [
            (140, HEIGHT - 210), (360, HEIGHT - 290), (560, HEIGHT - 370),
            (760, HEIGHT - 270), (970, HEIGHT - 430), (1020, HEIGHT - 430)
        ]
        for x, y in coins_positions:
            coins.add(Coin(x, y))

        enemies.add(Enemy(350, HEIGHT - 76 - 36, 320, 500, speed=3))
        enemies.add(Enemy(620, HEIGHT - 76 - 36, 600, 820, speed=4))
        enemies.add(Enemy(850, HEIGHT - 76 - 36, 820, 1000, speed=3))

    # 🌋 Nivel 3 - Final (más alto, más enemigos, más monedas)
    elif level_number == 3:
        platforms.add(Platform(0, HEIGHT - 40, WIDTH + 300, 40))
        platforms.add(Platform(150, HEIGHT - 160, 150))
        platforms.add(Platform(350, HEIGHT - 280, 150))
        platforms.add(Platform(550, HEIGHT - 350, 150))
        platforms.add(Platform(750, HEIGHT - 240, 150))
        platforms.add(Platform(950, HEIGHT - 320, 150))
        platforms.add(Platform(1200, HEIGHT - 400, 200)) 

        coins_positions = [
            (180, HEIGHT - 230), (400, HEIGHT - 310), (600, HEIGHT - 380),
            (800, HEIGHT - 270), (1000, HEIGHT - 350), (1250, HEIGHT - 430),
            (1300, HEIGHT - 430)
        ]
        for x, y in coins_positions:
            coins.add(Coin(x, y))

        enemies.add(Enemy(330, HEIGHT - 76 - 36, 300, 480, speed=3))
        enemies.add(Enemy(580, HEIGHT - 76 - 36, 560, 720, speed=4))
        enemies.add(Enemy(830, HEIGHT - 76 - 36, 820, 1000, speed=3))
        enemies.add(Enemy(1050, HEIGHT - 76 - 36, 1040, 1180, speed=4))

    return platforms, coins, enemies



# ------- Game loop -------
def main():
    level = 1
    max_levels = 3

    # Crear primer nivel
    platforms, coins, enemies = create_level(level)
    all_sprites = pygame.sprite.Group(platforms, coins, enemies)
    player = Player(50, HEIGHT - 200)
    player_group = pygame.sprite.GroupSingle(player)

    # Variables
    camera_x = 0
    running = True
    paused = False
    win = False
    lose = False
    enemies_defeated = 0
    current_mission = 1
    LEVEL_END = 1000 if level == 2 else WIDTH - 50

    def get_mission_text():
        if level == 1:
            if current_mission == 1:
                return "Misión 1: Recolecta 3 monedas"
            elif current_mission == 2:
                return "Misión 2: Derrota 1 enemigo"
            elif current_mission == 3:
                return "Misión 3: Llega al final del nivel"
        elif level == 2:
            if current_mission == 1:
                return "Misión 1: Recolecta 5 monedas"
            elif current_mission == 2:
                return "Misión 2: Derrota 2 enemigos"
            elif current_mission == 3:
                return "Misión 3: Llega al castillo"
        elif level == 3:
            if current_mission == 1:
                return "Misión 1: Recolecta 6 monedas"
            elif current_mission == 2:
                return "Misión 2: Derrota 3 enemigos"
            elif current_mission == 3:
                return "Misión 3: Llega al castillo final"
        return "¡Todas las misiones completadas!"

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                    player.jump()
                if event.key == pygame.K_p:
                    paused = not paused
                if event.key == pygame.K_r and (win or lose):
                    # Reiniciar todo el juego
                    level = 1
                    platforms, coins, enemies = create_level(level)
                    all_sprites = pygame.sprite.Group(platforms, coins, enemies)
                    player = Player(50, HEIGHT - 200)
                    enemies_defeated = 0
                    current_mission = 1
                    win = lose = False

        if not paused and not win and not lose:
            prev_enemy_count = len(enemies)
            player.update(platforms, coins, enemies)
            enemies.update()

            if len(enemies) < prev_enemy_count:
                enemies_defeated += 1

            # --- MISIONES NIVEL 1 ---
            if level == 1:
                if current_mission == 1 and player.score >= 30:
                    current_mission = 2
                elif current_mission == 2 and enemies_defeated >= 1:
                    current_mission = 3
                elif current_mission == 3 and player.rect.x >= LEVEL_END - 20:
                    # Pasar a nivel 2
                    level = 2
                    platforms, coins, enemies = create_level(level)
                    all_sprites = pygame.sprite.Group(platforms, coins, enemies)
                    player.respawn()
                    enemies_defeated = 0
                    current_mission = 1
                    LEVEL_END = 1050
                    continue

            # --- MISIONES NIVEL 2 ---
            elif level == 2:
                if current_mission == 1 and player.score >= 50:
                    current_mission = 2
                elif current_mission == 2 and enemies_defeated >= 2:
                    current_mission = 3
                elif current_mission == 3 and player.rect.x >= LEVEL_END - 20:
                    # Pasar a nivel 3
                    level = 3
                    platforms, coins, enemies = create_level(level)
                    all_sprites = pygame.sprite.Group(platforms, coins, enemies)
                    player.respawn()
                    enemies_defeated = 0
                    current_mission = 1
                    LEVEL_END = 1300
                    continue

                elif level == 3:
                    if current_mission == 1 and player.score >= 60:
                        current_mission = 2
                    elif current_mission == 2 and enemies_defeated >= 3:
                        current_mission = 3
                    elif current_mission == 3 and player.rect.x >= LEVEL_END - 20:
                        win = True
       
        if player.lives <= 0 or player.rect.top > HEIGHT + 200:
            lose = True
       
        cam_target_x = player.rect.centerx - WIDTH // 4
        camera_x += (cam_target_x - camera_x) * 0.1
        camera_x = max(camera_x, 0)

       
        screen.fill(SKY)
        for g in (platforms, coins, enemies):
            for obj in g:
                screen.blit(obj.image, (obj.rect.x - camera_x, obj.rect.y))
        screen.blit(player.image, (player.rect.x - camera_x, player.rect.y))

        draw_text(screen, f"Nivel {level}", 24, 10, 10)
        draw_text(screen, f"Puntos: {player.score}", 24, 10, 36)
        draw_text(screen, f"Vidas: {player.lives}", 24, 10, 62)
        draw_text(screen, get_mission_text(), 24, 10, 88, color=(50, 50, 255))

        if paused:
            draw_text(screen, "PAUSADO - Pulsa P para continuar", 36, WIDTH//2 - 200, HEIGHT//2 - 20)

        if win:
            draw_text(screen, "¡HAS COMPLETADO TODOS LOS NIVELES! ", 36, WIDTH//2 - 350, HEIGHT//2 - 20)
            draw_text(screen, "Pulsa R para reiniciar el juego", 24, WIDTH//2 - 120, HEIGHT//2 + 30)

        if lose:
            draw_text(screen, "HAS PERDIDO", 36, WIDTH//2 - 100, HEIGHT//2 - 20)
            draw_text(screen, "Pulsa R para reiniciar", 24, WIDTH//2 - 100, HEIGHT//2 + 30)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
