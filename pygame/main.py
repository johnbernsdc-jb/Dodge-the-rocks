import pygame
import random
import sys
import math

# -----------------------------
# INITIAL SETUP (initialize pygame and audio system)
# -----------------------------
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# Load and play background music in loop
pygame.mixer.music.load("bgmusic.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

# Create fullscreen game window and get screen size
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Dodge the Rocks")

# Fonts used for UI text (menu, score, lives)
font = pygame.font.SysFont(None, 60)
small_font = pygame.font.SysFont(None, 40)

clock = pygame.time.Clock()

# -----------------------------
# LOAD GAME ASSETS (images used in game)
# -----------------------------
background = pygame.image.load("bg.jpg")
background = pygame.transform.smoothscale(background, (WIDTH, HEIGHT))

button_img = pygame.image.load("button1.png")
button_img = pygame.transform.smoothscale(button_img, (200, 70))

# Logo image used in main menu
logo_img = pygame.image.load("bgpicture.png")
logo_img = pygame.transform.smoothscale(logo_img, (500, 250))

# Player character image
player_size = 70
player_img = pygame.image.load("player.png")
player_img = pygame.transform.smoothscale(player_img, (player_size, player_size))

# Enemy (rock) image
enemy_size = 70
rock_img = pygame.image.load("rock.jpg")
rock_img = pygame.transform.smoothscale(rock_img, (enemy_size, enemy_size))

# -----------------------------
# GAME SETTINGS (difficulty + speed variables)
# -----------------------------
enemy_speed = 7
spawn_delay = 20
player_speed = 10

# Game state variables
enemies = []
score = 0
spawn_timer = 0
lives = 3

# Invincibility system after taking damage
invincible = False
invincible_timer = 0
invincible_time = 2000


# -----------------------------
# MAIN MENU (difficulty selection screen)
# -----------------------------
def start_menu():
    global enemy_speed, spawn_delay

    pressed_button = None
    press_time = 0

    while True:
        screen.blit(background, (0, 0))

        # Logo animation (floating effect for visual polish)
        float_y = 10 * math.sin(pygame.time.get_ticks() * 0.003)
        screen.blit(logo_img, (WIDTH // 2 - 250, 80 + float_y))

        mouse = pygame.mouse.get_pos()
        click = pygame.mouse.get_pressed()

        # Difficulty buttons
        buttons = [
            ("EASY", WIDTH // 2 - 100, 300),
            ("NORMAL", WIDTH // 2 - 100, 400),
            ("HARD", WIDTH // 2 - 100, 500),
        ]

        for text, x, y in buttons:
            rect = pygame.Rect(x, y, 200, 70)

            # Detect hover and click state
            is_hover = rect.collidepoint(mouse)
            is_pressed = (pressed_button == text)

            draw_y = y

            # Button press visual effect
            if is_pressed:
                draw_y = y + 6
            elif is_hover:
                draw_y = y - 2

            screen.blit(button_img, (x, draw_y))

            # Hover highlight effect
            if is_hover and not is_pressed:
                hover = pygame.Surface((200, 70), pygame.SRCALPHA)
                hover.fill((255, 255, 255, 40))
                screen.blit(hover, (x, draw_y))

            # Button label text
            label = small_font.render(text, True, (255, 255, 255))
            screen.blit(label, (x + 55, draw_y + 18))

            # Handle difficulty selection
            if is_hover and click[0] and pressed_button is None:
                pressed_button = text
                press_time = pygame.time.get_ticks()

                if text == "EASY":
                    enemy_speed = 5
                    spawn_delay = 30
                elif text == "NORMAL":
                    enemy_speed = 7
                    spawn_delay = 20
                elif text == "HARD":
                    enemy_speed = 10
                    spawn_delay = 12

        # Wait briefly so button animation is visible before starting game
        if pressed_button:
            if pygame.time.get_ticks() - press_time > 120:
                return

        # Handle window close event
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        pygame.display.update()
        clock.tick(60)


# -----------------------------
# RESET GAME STATE (used when restarting)
# -----------------------------
def reset_game():
    global player_x, player_y, enemies, score, spawn_timer, lives, invincible

    player_x = WIDTH // 2 - player_size // 2
    player_y = HEIGHT - 120

    enemies = []
    score = 0
    spawn_timer = 0
    lives = 3
    invincible = False


# -----------------------------
# SPAWN ENEMY (creates falling rocks)
# -----------------------------
def spawn_enemy():
    x = random.randint(0, WIDTH - enemy_size)
    enemies.append([x, -enemy_size])


# -----------------------------
# DRAW PLAYER (includes blinking when invincible)
# -----------------------------
def draw_player(x, y):
    if not invincible or (pygame.time.get_ticks() // 100) % 2 == 0:
        screen.blit(player_img, (x, y))


# -----------------------------
# DRAW ENEMIES (render all falling rocks)
# -----------------------------
def draw_enemies():
    for e in enemies:
        screen.blit(rock_img, (e[0], e[1]))


# -----------------------------
# COLLISION DETECTION (player vs enemy hitbox)
# -----------------------------
def check_collision(px, py, ex, ey):
    return (
        px < ex + enemy_size and
        px + player_size > ex and
        py < ey + enemy_size and
        py + player_size > ey
    )


# -----------------------------
# GAME OVER SCREEN
# -----------------------------
def game_over():
    screen.blit(background, (0, 0))
    text = font.render("GAME OVER", True, (255, 0, 0))
    screen.blit(text, (WIDTH // 2 - 150, HEIGHT // 2))
    pygame.display.update()
    pygame.time.delay(2000)


# -----------------------------
# START GAME
# -----------------------------
start_menu()
reset_game()

running = True

while running:

    screen.blit(background, (0, 0))

    # Handle input events (quit / escape key)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    # Player movement logic (left/right controls)
    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] and player_x > 0:
        player_x -= player_speed

    if keys[pygame.K_RIGHT] and player_x < WIDTH - player_size:
        player_x += player_speed

    # Enemy spawning system (timed spawn)
    spawn_timer += 1
    if spawn_timer > spawn_delay:
        spawn_enemy()
        spawn_timer = 0

    # Move enemies downward and remove off-screen ones
    new_enemies = []
    for e in enemies:
        e[1] += enemy_speed
        if e[1] < HEIGHT:
            new_enemies.append(e)
        else:
            score += 1

    enemies = new_enemies

    # Handle invincibility timer after damage
    if invincible:
        if pygame.time.get_ticks() - invincible_timer > invincible_time:
            invincible = False

    # Check collision between player and enemies
    hit = False
    for e in enemies:
        if check_collision(player_x, player_y, e[0], e[1]):
            hit = True
            break

    # Apply damage and life system
    if hit and not invincible:
        lives -= 1
        enemies = []

        invincible = True
        invincible_timer = pygame.time.get_ticks()

        player_x = WIDTH // 2 - player_size // 2
        player_y = HEIGHT - 120

        # Restart game if no lives remain
        if lives <= 0:
            game_over()
            start_menu()
            reset_game()

    # Draw game objects
    draw_player(player_x, player_y)
    draw_enemies()

    # HUD display (score and lives)
    text1 = small_font.render(f"Score: {score}", True, (0, 0, 0))
    text2 = small_font.render(f"Lives: {lives}", True, (0, 0, 0))

    screen.blit(text1, (20, 20))
    screen.blit(text2, (20, 60))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()