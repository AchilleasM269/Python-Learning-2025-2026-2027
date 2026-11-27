import pygame
from pathlib import Path as P

pygame.init() 

screen = pygame.display.set_mode((640,640))

image_path = P(__file__).parent / "potato.png"
potato_img = pygame.image.load(str(image_path)).convert()


running = True
x = 0
while running:

    screen.blit(potato_img, (x, 30))

    x +=1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()

pygame.quit()
