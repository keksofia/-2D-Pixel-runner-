import pygame
from sys import exit
from random import randint, choice

# ===============================
# === PLAYER CLASS (Pig) ===
# ===============================
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()

        # --- Load animations ---
        pig_walk1 = pygame.image.load('C:/game/Pig/Pig1.png').convert_alpha()
        pig_walk1 = pygame.transform.scale(pig_walk1, (120, 120))
        pig_walk4 = pygame.image.load('C:/game/Pig/Pig4.png').convert_alpha()
        pig_walk4 = pygame.transform.scale(pig_walk4, (120, 120))
        self.walk_frames = [pig_walk1, pig_walk4]
        self.frame_index = 0

        self.jump_frame = pygame.image.load('C:/game/Pig/Pig2.png').convert_alpha()
        self.jump_frame = pygame.transform.scale(self.jump_frame, (120, 120))

        # --- Player setup ---
        self.image = self.walk_frames[self.frame_index]
        self.rect = self.image.get_rect(midbottom=(300, 403))
        self.gravity = 0

        # --- Jump sound ---
        self.jump_sound = pygame.mixer.Sound('C:/game/audio/jump.wav')  
        self.jump_sound.set_volume(0.5)

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and self.rect.bottom >= 403:
            self.gravity = -20
            self.jump_sound.play()

        if pygame.mouse.get_pressed()[0]:  # Click jump
            mouse_pos = pygame.mouse.get_pos()
            if self.rect.collidepoint(mouse_pos) and self.rect.bottom >= 403:
                self.gravity = -20
                self.jump_sound.play()

    def apply_gravity(self):
        self.gravity += 1
        self.rect.y += self.gravity
        if self.rect.bottom >= 403:
            self.rect.bottom = 403

    def animate(self):
        if self.rect.bottom < 403:
            self.image = self.jump_frame
        else:
            self.frame_index += 0.1
            if self.frame_index >= len(self.walk_frames):
                self.frame_index = 0
            self.image = self.walk_frames[int(self.frame_index)]

    def update(self):
        self.handle_input()
        self.apply_gravity()
        self.animate()


# ==================================
# === OBSTACLE CLASS (Slime/Bat) ===
# ==================================
class Obstacle(pygame.sprite.Sprite):
    def __init__(self, type):
        super().__init__()
        self.opacity = 0
        self.is_slime = (type == 'slime')

        if self.is_slime:
            frame1 = pygame.image.load('C:/game/Slime/Slime1.png').convert_alpha()
            frame2 = pygame.image.load('C:/game/Slime/Slime2.png').convert_alpha()
            y_pos = 435
        else:
            frame1 = pygame.image.load('C:/game/Bat/Bat1.png').convert_alpha()
            frame2 = pygame.image.load('C:/game/Bat/Bat2.png').convert_alpha()
            y_pos = randint(150, 300)  

        frame1 = pygame.transform.scale(frame1, (120, 120))
        frame2 = pygame.transform.scale(frame2, (120, 120))
        self.frames = [frame1, frame2]
        self.frame_index = 0

        self.image = self.frames[self.frame_index].copy()
        self.image.set_alpha(self.opacity)
        self.rect = self.image.get_rect(bottomright=(1200, y_pos))

    def animate(self):
        self.frame_index += 0.1
        if self.frame_index >= len(self.frames):
            self.frame_index = 0
        frame = self.frames[int(self.frame_index)].copy()
        frame.set_alpha(self.opacity)
        self.image = frame

    def fade_in(self):
        self.opacity = min(255, self.opacity + 15)

    def move(self):
        self.rect.x -= 6

    def destroy_if_offscreen(self):
        if self.rect.x <= -100:
            self.kill()

    def update(self):
        self.fade_in()
        self.animate()
        self.move()
        self.destroy_if_offscreen()


# =======================
# === GAME FUNCTIONS ===
# =======================
def display_score():
    current_time = int(pygame.time.get_ticks() / 1000) - start_time
    score_surf = test_font.render(f'Score: {current_time}', False, (64, 64, 64))
    score_rect = score_surf.get_rect(center=(580, 50))
    screen.blit(score_surf, score_rect)
    return current_time


def collision_check():
    for obstacle in obstacle_group:
        if obstacle.opacity > 100:
            if player.sprite.rect.inflate(-40, -40).colliderect(obstacle.rect.inflate(-60, -60)):
                obstacle_group.empty()
                return False
    return True


# ============================
# === MAIN GAME INITIALIZE ===
# ============================

# --- Pre-init mixer to fix silent sound issues ---
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

screen = pygame.display.set_mode((1200, 600))
pygame.display.set_caption('Runner')
clock = pygame.time.Clock()
test_font = pygame.font.Font('C:/game/Font/Pixeltype.ttf', 50)

game_active = False
start_time = 0
score = 0

# --- Background music ---
pygame.mixer.music.load('C:/game/audio/music.wav')
pygame.mixer.music.set_volume(0.3)
pygame.mixer.music.play(loops=-1) 

# Backgrounds
sky_surface = pygame.image.load('C:/game/Graphics/Sky2.png').convert() 
sky_width = sky_surface.get_width()
sky_x1 = 0
sky_x2 = sky_width

ground_surface = pygame.image.load('C:/game/Graphics/Ground2.png').convert_alpha()
ground_width = ground_surface.get_width()
ground_x1 = 0
ground_x2 = ground_width

# Sprite Groups
player = pygame.sprite.GroupSingle()
player.add(Player())
obstacle_group = pygame.sprite.Group()

# Intro screen setup
pig_stand = pygame.image.load('C:/game/Pig/Pig5.png').convert_alpha()
pig_stand = pygame.transform.smoothscale(pig_stand, (280, 280))
pig_stand_rect = pig_stand.get_rect(center=(600, 300))

game_name = test_font.render('Pixel Runner', False, (30, 80, 50))
game_name_rect = game_name.get_rect(center=(606, 110))

game_message = test_font.render('Press SPACE to run', False, (30, 80, 50))
game_message_rect = game_message.get_rect(center=(606, 500))

# Timers
obstacle_timer = pygame.USEREVENT + 1
pygame.time.set_timer(obstacle_timer, 1400)


# =======================
# === MAIN GAME LOOP ===
# =======================
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if game_active:
            if event.type == obstacle_timer:
                obstacle_group.add(Obstacle(choice(['slime', 'bat', 'slime'])))
        else:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                game_active = True
                start_time = int(pygame.time.get_ticks() / 1000)

    if game_active:
        # --- РУХ ТА МАЛЮВАННЯ ФОНІВ ---
        # Рухаємо небо
        sky_x1 -= 1
        sky_x2 -= 1
        # Коли перше зображення виходить з екрана, ставимо його одразу за другим
        if sky_x1 <= -sky_width:
            sky_x1 = sky_x2 + sky_width
        # Коли друге зображення виходить з екрана, ставимо його одразу за першим
        if sky_x2 <= -sky_width:
            sky_x2 = sky_x1 + sky_width
        screen.blit(sky_surface, (sky_x1, 0))
        screen.blit(sky_surface, (sky_x2, 0))

        # Рухаємо землю
        ground_x1 -= 6
        ground_x2 -= 6
        if ground_x1 <= -ground_width:
            ground_x1 = ground_x2 + ground_width
        if ground_x2 <= -ground_width:
            ground_x2 = ground_x1 + ground_width
        screen.blit(ground_surface, (ground_x1, 400))
        screen.blit(ground_surface, (ground_x2, 400))
        # ------------------------------------

        score = display_score()

        player.draw(screen)
        player.update()

        obstacle_group.draw(screen)
        obstacle_group.update()

        game_active = collision_check()

    else:
        screen.fill("#8EB980")
        screen.blit(pig_stand, pig_stand_rect)

        score_message = test_font.render(f'Your score: {score}', False, (30, 80, 50))
        score_message_rect = score_message.get_rect(center=(606, 500))
        screen.blit(game_name, game_name_rect)

        if score == 0:
            screen.blit(game_message, game_message_rect)
        else:
            screen.blit(score_message, score_message_rect)

    pygame.display.update()
    clock.tick(60)
