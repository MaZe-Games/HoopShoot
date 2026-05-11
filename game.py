
import pygame
import math
import subprocess
import sys

difficulty = "Medium"
bg_index = 0

if len(sys.argv) > 1:
    difficulty = sys.argv[1]

if len(sys.argv) > 2:
    bg_index = int(sys.argv[2])

from button import Button

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

bg1 = pygame.image.load("Background.png")
bg2 = pygame.image.load("Background2.png")
bg3 = pygame.image.load("Background3.jpg")

bg1 = pygame.transform.scale(bg1, (WIDTH, HEIGHT))
bg2 = pygame.transform.scale(bg2, (WIDTH, HEIGHT))
bg3 = pygame.transform.scale(bg3, (WIDTH, HEIGHT))

backgrounds = [bg1, bg2, bg3]
current_bg = backgrounds[bg_index]

pygame.display.set_caption("Menu")
fps = 60
timer = pygame.time.Clock()

if difficulty == "Easy":
    BALL_SIZE = 30
    HOOP_WIDTH = 600
    HOOP_HEIGHT = 300

elif difficulty == "Hard":
    BALL_SIZE = 50
    HOOP_WIDTH = 400
    HOOP_HEIGHT = 200

else:  # Medium
    BALL_SIZE = 40
    HOOP_WIDTH = 500
    HOOP_HEIGHT = 250


BALL_SPRITE = pygame.image.load("bball.png").convert_alpha()
BALL_SPRITE = pygame.transform.smoothscale(
    BALL_SPRITE,
    (BALL_SIZE, BALL_SIZE)
)

HOOP_SPRITE = pygame.image.load("hoop_no_bg.png").convert_alpha()
HOOP_SPRITE = pygame.transform.smoothscale(
    HOOP_SPRITE,
    (HOOP_WIDTH, HOOP_HEIGHT)
)

HOOP_SPRITE = pygame.transform.flip(HOOP_SPRITE, True, False)


HOOP_X, HOOP_Y = 560, 180
BACKBOARD = pygame.Rect(HOOP_X + 50, HOOP_Y - 40, 10, 80)
RIM_LEFT = (HOOP_X - 21, HOOP_Y + 35)
RIM_RIGHT = (HOOP_X + 40, HOOP_Y + 35)
RIM_RADIUS = 10

IDLE = "idle"
HOLDING = "holding"
PULLING = "pulling"
LAUNCHED = "launched"

state = IDLE

menu_button = Button("Menu", (10, 10))



class Ball:
    def __init__(self, x, y):
        self.start_x = x
        self.start_y = y
        self.x = float(x)
        self.y = float(y)
        self.radius = BALL_SIZE // 2
        self.velocity_x = 0
        self.velocity_y = 0
        self.gravity = 0.4
        self.omega = 0
        self.magnus_c = 0.12
        self.spin_decay = 0.99

    def update(self):
        if state == LAUNCHED:
            magnus_x = self.magnus_c * self.omega * self.velocity_y
            magnus_y = self.magnus_c * self.omega * self.velocity_x
            self.velocity_x += magnus_x
            self.velocity_y += magnus_y + self.gravity
            self.x += self.velocity_x
            self.y += self.velocity_y
            self.omega *= self.spin_decay


    def reset(self):
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.velocity_x = 0
        self.velocity_y = 0
        self.omega = 0

    def draw(self, surface):
        rect = BALL_SPRITE.get_rect(center=(int(self.x), int(self.y))) 
        surface.blit(BALL_SPRITE, rect)

    def contains_point(self, mx, my):
        return math.hypot(mx - self.x, my - self.y) <= self.radius
    

def draw(surface):
    rect = HOOP_SPRITE.get_rect(center=(700, 250))
    surface.blit(HOOP_SPRITE, rect)




MAX_PULL = 50
POWER = 0.2

def calculate_velocity(ball_x, ball_y, mouse_x, mouse_y):
    dx = mouse_x - ball_x
    dy = mouse_y - ball_y
    distance = math.hypot(dx, dy)
    distance = min(distance, MAX_PULL)
    if distance > 0:
        velocity_x = -(dx / distance) * distance * POWER
        velocity_y = -(dy / distance) * distance * POWER
    else:
        velocity_x, velocity_y = 0.0, 0.0
    return velocity_x, velocity_y


def calculate_spin(click_y, ball_center_y, ball_radius, velocity_x, velocity_y):
    offset = (click_y - ball_center_y) / ball_radius
    offset = max(-1.0, min(1.0, offset))
    speed = math.hypot(velocity_x, velocity_y)
    max_omega = 0.4
    omega = offset * max_omega * (speed / 20)
    omega = max(-max_omega, min(max_omega, omega))

    return omega



ball = Ball(100, 300)
click_pos = None
drag_pos = None

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if menu_button.button.collidepoint(mx, my):
                subprocess.Popen([sys.executable, "menu.py", difficulty])
                running = False
            elif state == IDLE and ball.contains_point(mx, my):
                state = HOLDING
                click_pos = (mx, my)

        if event.type == pygame.MOUSEMOTION:
            if state == HOLDING:
                mx, my = event.pos
                dx = mx - ball.x
                dy = my - ball.y
                if math.hypot(dx, dy) > 5:
                    state = PULLING
            if state == PULLING:
                drag_pos = event.pos

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if state == PULLING and drag_pos is not None:
                velocity_x, velocity_y = calculate_velocity(ball.x, ball.y, drag_pos[0], drag_pos[1])
                ball.velocity_x = velocity_x
                ball.velocity_y = velocity_y
                ball.omega = calculate_spin(click_pos[1], ball.y, ball.radius, velocity_x, velocity_y)
                state = LAUNCHED
            elif state == HOLDING:
                state = IDLE
    ball.update()
    ball_rect = pygame.Rect(int(ball.x - ball.radius), int(ball.y - ball.radius), ball.radius * 2, ball.radius * 2)
    if ball_rect.colliderect(BACKBOARD) and state == LAUNCHED:
        ball.velocity_x *= -0.6

    for rim in [RIM_LEFT, RIM_RIGHT]:
        dist = math.hypot(ball.x - rim[0], ball.y - rim[1])
        if dist < ball.radius + RIM_RADIUS and state == LAUNCHED:
            normal_x = (ball.x - rim[0]) / dist
            normal_y = (ball.y - rim[1]) / dist
            speed = ball.velocity_x * normal_x + ball.velocity_y * normal_y
            ball.velocity_x -= 2 * speed * normal_x * 0.7
            ball.velocity_y -= 2 * speed * normal_y * 0.7

    if state == LAUNCHED:
        if ball.x < -50 or ball.x > WIDTH + 50 or ball.y > HEIGHT + 50:
            ball.reset()
            state = IDLE



    screen.blit(current_bg, (0, 0))
    ball.draw(screen)
    menu_button.draw(screen)
    draw(screen)
    pygame.display.flip()
    timer.tick(fps)

pygame.quit()