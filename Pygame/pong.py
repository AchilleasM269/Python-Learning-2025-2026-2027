import pygame as pg
import random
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

    score_1_surface = score_font.render(str(player_1_score), True, "green")
    score_1_rect = score_1_surface.get_rect(midtop=(screen_rect.width // 4, 20))
    screen.blit(score_1_surface, score_1_rect)

    score_2_surface = score_font.render(str(player_2_score), True, "green")
    score_2_rect = score_2_surface.get_rect(midtop=(screen_rect.width * 3 // 4, 20))
    screen.blit(score_2_surface, score_2_rect)

    pg.display.update()

def start_ball(direction_x):
    # put the ball in the center, wait a moment, then send it straight sideways
    global ball_direction_x, ball_direction_y, ball_wait
    ball.center = screen_rect.center
    ball_direction_x = direction_x
    ball_direction_y = 0
    ball_wait = 60  # frames to wait (60 = 1 second)

def bounce_off_player(player):
    global ball_direction_x, ball_direction_y
    ball_direction_x *= -1
    if ball_direction_y == 0:
        # first hit of the round: the ball starts going up or down
        if ball.centery < player.centery:
            ball_direction_y = -1
        elif ball.centery > player.centery:
            ball_direction_y = 1
        else:
            ball_direction_y = random.choice([-1, 1])

def update_ball_position():
    global ball_direction_y, ball_wait, player_1_score, player_2_score
    if ball_wait > 0:
        ball_wait -= 1
        return

    ball.x += ball_speed_x * ball_direction_x
    ball.y += ball_speed_y * ball_direction_y
    if ball.colliderect(player_1):
        bounce_off_player(player_1)
    if ball.colliderect(player_2):
        bounce_off_player(player_2)

    if ball.top <= screen_rect.top or ball.bottom >= screen_rect.bottom:
        ball_direction_y *= -1

    if ball.left <= screen_rect.left:
        # player 1 missed, player 2 scores
        player_2_score += 1
        start_ball(1)
    elif ball.right >= screen_rect.right:
        # player 2 missed, player 1 scores
        player_1_score += 1
        start_ball(-1)

def update_player_1_pos():
    player_1.y += player_1_speed_y

    if player_1.bottom >= screen_rect.bottom:
        player_1.bottom = screen_rect.bottom
    elif player_1.top <= screen_rect.top:
        player_1.top = screen_rect.top

def update_player_2_pos():
    player_2.y += player_2_speed_y

    if player_2.top <= screen_rect.top:
        player_2.top = screen_rect.top
    if player_2.bottom >= screen_rect.bottom:
        player_2.bottom = screen_rect.bottom

# Initialize pygame graphics
pg.init()

screen = pg.display.set_mode((1000, 800))
pg.display.set_caption("Pong Game")
screen_rect = screen.get_rect()

clock = pg.time.Clock()

score_font = pg.font.Font(None, 74)
player_1_score = 0
player_2_score = 0

ball = pg.Rect(0, 0, 30, 30)
ball_speed_x = 6
ball_speed_y = 6
start_ball(1)

player_1 = pg.Rect(0, 0, 20, 100)
player_1.midleft = screen_rect.midleft
player_2 = pg.Rect(0, 0, 20, 100)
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