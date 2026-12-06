import pygame as pg
import sys

def check_user():
    global player_1_speed_y, player_2_speed_y
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_w:
                player_1_speed_y = -6
            elif event.key == pg.K_s:
                player_1_speed_y = 6
            elif event.key == pg.K_UP:
                player_2_speed_y = -6
            elif event.key == pg.K_DOWN:
                player_2_speed_y = 6
        elif event.type == pg.KEYUP:
            if event.key == pg.K_w:
                 player_1_speed_y = 0
            elif event.key == pg.K_s:
                player_1_speed_y = 0
            elif event.key == pg.K_UP:
                player_2_speed_y = 0
            elif event.key == pg.K_DOWN:
                player_2_speed_y = 0


def update_screen():
    screen.fill("black")
    pg.draw.line(screen, "green", screen_rect.midtop, screen_rect.midbottom)
    pg.draw.ellipse(screen, "green", ball)
    pg.draw.rect(screen, "green", player_1)
    pg.draw.rect(screen, "green", player_2)
    pg.display.update()

def update_ball_position():
    global ball_direction_x, ball_direction_y
    ball.x += ball_speed_x * ball_direction_x
    ball.y += ball_speed_y * ball_direction_y
    if ball.colliderect(player_1):
        ball_direction_x *= -1
    if ball.colliderect(player_2):
         ball_direction_x *= -1
    if ball.right >= screen_rect.right:
        last_winner = "player_1"
        ball.center = screen_rect.center
        ball_direction_y = 0
        ball_direction_x = -6
    

    if ball.right >= screen_rect.right or ball.left <= screen_rect.left:
        ball_direction_x *= -1

    if ball.top <= screen_rect.top or ball.bottom >= screen_rect.bottom:
        ball_direction_y *= -1

def update_player_1_pos():
    player_1.y += player_1_speed_y
    if player_1.top <= screen_rect.top:
        player_1.top = screen_rect.top
    if player_1.bottom >= screen_rect.bottom:
            player_1.bottom = screen_rect.bottom

def update_player_2_pos():
    player_2.y += player_2_speed_y
    if player_2.top <= screen_rect.top:
            player_2.top = screen_rect.top
    if player_2.bottom >= screen_rect.bottom:
        player_2.bottom = screen_rect.bottom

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

player_1 = pg.Rect(0,0, 20, 100)
player_1.midleft = screen_rect.midleft
player_2 = pg.Rect(0,0, 20, 100)
player_2.midright = screen_rect.midright

player_1_speed_y = 0
player_2_speed_y = 0

running = True
while running:
    check_user()
    update_ball_position()
    update_player_1_pos()
    update_player_2_pos()
    update_screen()
    clock.tick(60)