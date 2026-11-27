import turtle

# Screen setup
screen = turtle.Screen()
screen.title("Map of Greece (Simplified)")
screen.bgcolor("lightblue")

# Turtle setup
greece = turtle.Turtle()
greece.speed(3)
greece.color("black", "lightgreen")
greece.pensize(2)

def draw_shape(points):
    greece.penup()
    greece.goto(points[0])
    greece.pendown()
    greece.begin_fill()
    for p in points[1:]:
        greece.goto(p)
    greece.goto(points[0])
    greece.end_fill()

# --- Mainland Greece (very simplified) ---
mainland = [
    (-50, 150), (50, 170), (120, 140), (160, 80),
    (140, 20), (100, -20), (80, -80),
    (20, -120), (-20, -80), (-60, -40),
    (-120, 20), (-140, 80), (-100, 130)
]

draw_shape(mainland)

# --- Peloponnese ---
peloponnese = [
    (-40, -120), (40, -120), (80, -170),
    (40, -210), (-20, -200), (-60, -160)
]

draw_shape(peloponnese)

# --- Crete ---
crete = [
    (-120, -280), (-40, -270), (40, -275),
    (120, -280), (40, -300), (-40, -300)
]

draw_shape(crete)

# --- Islands (dots) ---
greece.penup()
greece.color("black")
for island in [(-10, -40), (20, -20), (60, -10), (100, 0), (80, -40)]:
    greece.goto(island)
    greece.dot(8)

greece.hideturtle()
screen.mainloop()
