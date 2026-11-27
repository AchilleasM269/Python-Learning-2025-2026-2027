import pygame as pg
import sys

def check_user():
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

def update_screen():
    pg.display.update()

# Initialiaze pygame graphics
pg.init()

screen = pg.display.set_mode((500,500))
pg.display.set_caption("nil")
screen_rect = screen.get_rect()

clock = pg.time.Clock()

running = True
while running:
    check_user()
    update_screen()
    clock.tick(60)