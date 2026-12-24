"""turtledemo/colormixer.py"""
od turtle importuj Screen, Turtle, mainloop

klasa ColorTurtle(Turtle):

    definiuj __init__(self, x, y):
        Turtle.__init__(self)
        self.shape("turtle")
        self.resizemode("user")
        self.shapesize(3,3,5)
        self.pensize(10)
        self._color = [0,0,0]
        self.x = x
        self._color[x] = y
        self.color(self._color)
        self.speed(0)
        self.left(90)
        self.pu()
        self.goto(x,0)
        self.pd()
        self.sety(1)
        self.pu()
        self.sety(y)
        self.pencolor("gray25")
        self.ondrag(self.shift)

    definiuj shift(self, x, y):
        self.sety(maksimum(0,minimum(y,1)))
        self._color[self.x] = self.ycor()
        self.fillcolor(self._color)
        setbgcolor()

definiuj setbgcolor():
    screen.bgcolor(red.ycor(), green.ycor(), blue.ycor())

definiuj main():
    globalnie screen, red, green, blue
    screen = Screen()
    screen.delay(0)
    screen.setworldcoordinates(-1, -0.3, 3, 1.3)

    red = ColorTurtle(0, .5)
    green = ColorTurtle(1, .5)
    blue = ColorTurtle(2, .5)
    setbgcolor()

    writer = Turtle()
    writer.ht()
    writer.pu()
    writer.goto(1,1.15)
    writer.write("DRAG!",align="center",font=("Arial",30,("bold","italic")))
    zwróć "EVENTLOOP"

jeśli __name__ == "__main__":
    msg = main()
    wyświetl(msg)
    mainloop()
