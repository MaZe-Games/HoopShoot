import pygame
import subprocess
import sys
from button import Button

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
#Maki, baggrund
bg1 = pygame.image.load("Background.png")
bg2 = pygame.image.load("Background2.png")
bg3 = pygame.image.load("Background3.jpg")

bg1 = pygame.transform.scale(bg1, (WIDTH, HEIGHT))
bg2 = pygame.transform.scale(bg2, (WIDTH, HEIGHT))
bg3 = pygame.transform.scale(bg3, (WIDTH, HEIGHT))

current_bg = bg1
bg_index = 0
backgrounds = [bg1, bg2, bg3]

difficulty = "Medium"

pygame.display.set_caption("HoopShoot")
fps = 60
timer = pygame.time.Clock()

class VolumeSlider:
    def __init__(self, pos, width):
        self.pos = pos
        self.width = width
        self.handle_pos = pos[0]
        self.handle_radius = 10
        self.dragging = False

    def draw(self, surface):
        pygame.draw.line(surface, "black", (self.pos[0], self.pos[1]), (self.pos[0] + self.width, self.pos[1]), 5)
        pygame.draw.circle(surface, "dark orange", (int(self.handle_pos), self.pos[1]), self.handle_radius)

    def check_click(self):
        mx, my = pygame.mouse.get_pos()
        if (mx - self.handle_pos) ** 2 + (my - self.pos[1]) ** 2 <= self.handle_radius ** 2:
            if pygame.mouse.get_pressed()[0]:
                self.dragging = True
            else:
                self.dragging = False

    def update(self):
        if self.dragging:
            mx, _ = pygame.mouse.get_pos()
            self.handle_pos = max(self.pos[0], min(self.pos[0] + self.width, mx))
    
    def get_value(self):
        return (self.handle_pos - self.pos[0]) / self.width



def draw_menu(surface):
    command = 0
    play_button = Button("Play", (300, 200))
    change_difficulty_button = Button("Change difficulty", (300, 260))
    change_background_button = Button("Change background", (300, 320))
    play_button.draw(surface) 
    change_difficulty_button.draw(surface)
    change_background_button.draw(surface)
    return play_button, change_difficulty_button, change_background_button


volume_slider = VolumeSlider((550, 550), 200)


pygame.mixer.init()
pygame.mixer.music.load("menusik.mp3")
pygame.mixer.music.play(-1)


run = True
while run:
    screen.blit(current_bg, (0, 0))
    timer.tick(fps)

    play_button, change_difficulty_button, change_background_button = draw_menu(screen)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            run = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if play_button.check_click():
                subprocess.Popen([sys.executable, "game.py", difficulty, str(bg_index)])
                
                run = False


            elif change_difficulty_button.check_click():

                if difficulty == "Easy":
                    difficulty = "Medium"
                    print("Difficulty:", difficulty)
                    
                elif difficulty == "Medium":
                    difficulty = "Hard"
                    print("Difficulty:", difficulty)
                    
                else:
                    difficulty = "Easy"

                    print("Difficulty:", difficulty)

        elif change_background_button.check_click():
                bg_index += 1
                if bg_index >= len(backgrounds):
                    bg_index = 0
                current_bg = backgrounds[bg_index]

    volume_slider.check_click()
    volume_slider.update()
    volume_slider.draw(screen)
    pygame.mixer.music.set_volume(volume_slider.get_value())

    pygame.display.flip()

pygame.quit()