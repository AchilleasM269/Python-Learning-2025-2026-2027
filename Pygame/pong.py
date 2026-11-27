import pygame as pg
import sys

def check_user():
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

def update_screen():
    pg.draw.line(screen, "green", screen_rect.midtop, screen_rect.midbottom)
    pg.draw.rect(screen, "green", ball)
    pg.display.update()

# Initialiaze pygame graphics
pg.init()

screen = pg.display.set_mode((1000,800))
pg.display.set_caption("Pong Game")
screen_rect = screen.get_rect()

clock = pg.time.Clock()

ball = pg.Rect(0,0, 30, 30)

running = True
while running:
    check_user()
    update_screen()
    clock.tick(60)