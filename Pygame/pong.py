import pygame as pg
import sys

def check_user():
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()

def update_screen():
    screen.fill("black")
    pg.draw.line(screen, "green", screen_rect.midtop, screen_rect.midbottom)
    pg.draw.ellipse(screen, "green", ball)
    pg.display.update()

def update_ball_position():
    ball.x += ball_speed_x
    ball.y += ball_speed_y

# Initialiaze pygame graphics
pg.init()

screen = pg.display.set_mode((1000,800))
pg.display.set_caption("Pong Game")
screen_rect = screen.get_rect()

clock = pg.time.Clock()

ball = pg.Rect(0,0, 30, 30)
ball.center = screen_rect.center
ball_speed_x = 6
ball_speed_y = 6
ball_direction_x = 1
ball_direction_y = 1

running = True
while running:
    check_user()
    update_screen()
    update_ball_position()
    clock.tick(60)