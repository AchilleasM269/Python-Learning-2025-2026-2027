import turtle

k=turtle.Turtle()

for i in range(10000):
    k.speed(-10)
    k.width(1)
    k.right(50)
    k.forward(i)

turtle.done()