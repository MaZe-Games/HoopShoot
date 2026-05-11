import pygame
pygame.init()



class Button:
    def __init__(self, txt, pos):
        self.pos = pos
        self.button = pygame.rect.Rect((self.pos[0], self.pos[1]), (250, 50))
        self.text = txt
        self.font = pygame.font.SysFont("Arial", 30)


    def draw(self, surface):
        pygame.draw.rect(surface, "dark grey", self.button, 0, 5)
        text = self.font.render(self.text, True, "white")
        surface.blit(text, (self.pos[0] + 10, self.pos[1] + 10))

    def check_click(self):
        if self.button.collidepoint(pygame.mouse.get_pos()) and pygame.mouse.get_pressed()[0]:
            return True
        return False