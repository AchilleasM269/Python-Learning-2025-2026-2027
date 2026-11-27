import pygame as pg
import sys

def check_user():
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

def update_screen():
    pg.draw.line(screen, "red", screen_rect.bottomleft, screen_rect.topright, 5)
    pg.draw.line(screen, "red", screen_rect.bottomright, screen_rect.topleft, 5)

    pg.display.update()

# Initialiaze pygame graphics
pg.init()

screen = pg.display.set_mode((800,800))
pg.display.set_caption("X")
screen_rect = screen.get_rect()

clock = pg.time.Clock()

running = True
while running:
    check_user()
    update_screen()
    clock.tick(60)