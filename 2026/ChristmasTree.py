import turtle

t=turtle.Turtle()

t.screen.bgcolor("LightSalmon3")
t.fillcolor("chartreuse3")
t.begin_fill()
t.forward(200)
t.goto(100,150)
t.home()
t.end_fill()
t.penup()
t.goto(-15,75)
t.pendown()
t.begin_fill()
t.forward(250)
t.goto(100,200)
t.goto(-15,75)
t.end_fill()

turtle.done()